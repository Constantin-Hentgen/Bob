"""Commandes instantanées ou simples : aide, mémoire, objectifs, agenda, forme, météo, boucles, mème."""
import asyncio
import base64
import dataclasses
import datetime
import logging
from types import SimpleNamespace

from telegram import (InlineKeyboardButton, InlineKeyboardMarkup, InputMediaDocument, InputMediaPhoto, KeyboardButton,
                      ReplyKeyboardMarkup, ReplyKeyboardRemove, Update)
from telegram.ext import ContextTypes

from .. import agent, commands, dreeve, weather
from .. import calendar_store as cs
from ..config import TZ, settings
from ..formatting import md_escape
from ..memory import store
from ..services import NotFound
from ..services import dora
from .ui import send_text
from ..i18n import _, decimal

logger = logging.getLogger(__name__)

ROUTE_KM_CHOICES = (5, 8, 10, 12, 15)
SURFACE_LABELS = {"route": _("🛣️ Route"), "nature": _("🌲 Nature"), "mixte": _("🔀 Mixte")}
SURFACES = {"route": "paved", "nature": "unpaved", "mixte": "mixed"}   # mots de Bob → surface de Dora
NEVER_DONE_MIN = 0.8   # « jamais faite » : au moins 80 % hors des anciens tracés (sinon Dora renvoie la plus nouvelle)
POSITION_TTL = datetime.timedelta(hours=2)        # au-delà, une position partagée n'est plus utilisée
POSITION_WAIT = datetime.timedelta(minutes=15)    # délai pour répondre au bouton « envoyer ma position »
POSITION_AGE_SHOWN_MIN = 5                        # au-delà, Bob dit de quand date la position utilisée


class InfoMixin:
    """Méthodes de CoachBot pour les commandes d'information."""

    async def _command(self, update: Update, build) -> None:
        """Commande instantanée : `build()` (synchrone, exécuté hors boucle) renvoie le texte Markdown."""
        if not update.message or not await self._authorized(update):
            return
        try:
            text = await asyncio.to_thread(build)
        except Exception as e:
            logger.exception("Commande en échec")
            text = _("❌ Indisponible : {error}").format(error=md_escape(str(e)))
        await send_text(update.message.reply_text, text)

    async def on_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await self._command(update, lambda: commands.HELP_TEXT)

    async def on_memory(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/memory : ce que le coach a retenu (pour corriger : « oublie le #3 », « en fait je préfère… »)."""
        await self._command(update, lambda: (
            _("*🧠 Ce que je sais de toi*") + "\n" + md_escape(store.render(for_user=True))
            + "\n\n" + _("_Pour corriger : « oublie le #3 » ou dis-moi simplement ce qui a changé._")))

    async def on_meme(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/meme : un GIF ou mème qui résume la journée d'entraînement, pour rire."""
        if not update.message or not await self._authorized(update):
            return
        if not settings.giphy_api_key:
            await self._push(_("Pour les mèmes, il me faut une clé GIPHY (GIPHY_API_KEY dans la config) 😅"))
            return
        typing = asyncio.create_task(self._keep_typing(update))
        try:
            reply = await agent.ask(commands.MEME_PROMPT, chat_id=str(update.effective_chat.id), allow_writes=False,
                                    gif_on_demand=True)
        except Exception:
            logger.exception("/meme en échec")
            reply = agent.AgentReply(_("J'ai pas trouvé de mème à la hauteur de ta journée 🥲 Réessaie ?"))
        finally:
            typing.cancel()
        if reply.gif:
            reply = dataclasses.replace(reply, gif_moment="ouverture")   # le mème d'abord, la légende ensuite
        await self._deliver(reply, update=update)

    async def on_goals(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await self._command(update, lambda: commands.format_goals_reply(store.goals, datetime.datetime.now(TZ).date()))

    async def on_routes(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not update.message or not await self._authorized(update):
            return
        ask = commands.parse_route_args(context.args or [], settings.weather_locations)
        ask.surface = ask.surface or "mixte"
        await self._route_flow(update.message, ask, never_done=False)

    async def on_new_route(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/newroute [km] [route|nature|mixte] [lieu en texte libre] : ce qui manque est demandé par boutons."""
        if not update.message or not await self._authorized(update):
            return
        await self._route_flow(update.message, commands.parse_route_args(context.args or [], settings.weather_locations),
                               never_done=True)

    def _route_asks(self) -> dict:
        return self.__dict__.setdefault("_route_asks_store", {})

    def _recent_position(self) -> tuple[float, float, datetime.datetime, int] | None:
        """Dernière position partagée (lat, lon, quand, id du message) si elle est encore fraîche. Gardée en mémoire vive seulement :
        ni fichier, ni souvenirs, ni journaux."""
        position = self.__dict__.get("_position")
        if position and datetime.datetime.now(datetime.UTC) - position[2] > POSITION_TTL:
            position = self.__dict__["_position"] = None
        return position

    async def on_location(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Position partagée : on la retient et on propose des boucles (ou on reprend la demande qui l'attendait).
        Les mises à jour d'une position en direct (message modifié) ne font que la rafraîchir."""
        message = update.effective_message
        if not message or not message.location or not await self._authorized(update):
            return
        at = message.edit_date or message.date
        previous = self.__dict__.get("_position")
        if not previous or message.message_id >= previous[3]:   # un direct plus ancien n'écrase pas un point envoyé après
            self._position = (message.location.latitude, message.location.longitude, at, message.message_id)
        if update.edited_message is not None:
            return
        pending = self.__dict__.pop("_awaiting_position", None)
        if pending:
            await self._push(_("📍 Bien reçu !"), ReplyKeyboardRemove())
        if not self._recent_position():   # message resté en attente pendant une longue coupure
            return
        if pending and datetime.datetime.now(datetime.UTC) - pending[3] <= POSITION_WAIT:
            ask, never_done, ask_missing, __ = pending
            ask.here, ask.place, ask.query = True, None, ""
            await self._route_flow(message, ask, never_done, filled=True, ask_missing=ask_missing)
        else:
            await self._route_flow(message, commands.RouteAsk(here=True), never_done=False, ask_missing=True)

    async def _ask_position(self, ask: "commands.RouteAsk", never_done: bool, ask_missing: bool) -> None:
        """Un bot ne peut pas lire la position : bouton Telegram « envoyer ma position », la demande attend la réponse."""
        self._awaiting_position = (ask, never_done, ask_missing, datetime.datetime.now(datetime.UTC))
        button = KeyboardButton(_("📍 Envoyer ma position"), request_location=True)
        await self._push(_("Je pars d'où ? Envoie-moi ta position 📍"),
                         ReplyKeyboardMarkup([[button]], resize_keyboard=True, one_time_keyboard=True))

    async def _route_flow(self, message, ask: "commands.RouteAsk", never_done: bool, filled: bool = False,
                          ask_missing: bool | None = None) -> None:
        """Complète la demande (départ, agenda, puis boutons pour le revêtement et la distance), puis envoie les boucles.

        Départ : lieu demandé, sinon position partagée récente, sinon lieu de la séance, sinon premier lieu connu.
        `ask_missing` : demander par boutons ce qui manque (par défaut pour /newroute seulement)."""
        ask_missing = never_done if ask_missing is None else ask_missing
        if not filled:
            self.__dict__.pop("_awaiting_position", None)   # une nouvelle demande remplace celle qui attendait
            if not ask.place and not ask.query and self._recent_position():
                ask.here = True
            now = datetime.datetime.now(TZ)
            day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            try:   # la prochaine séance de la semaine à venir
                events = (await asyncio.to_thread(
                    cs.list_events, day, day + datetime.timedelta(days=commands.SESSION_LOOKAHEAD_DAYS + 1)))[0]
            except Exception:
                events = []
            ask = commands.fill_from_session(ask, settings.weather_locations, events, now)
        nowhere = not (ask.place or ask.query or settings.weather_locations)
        if (ask.here or nowhere) and not self._recent_position():   # aussi quand elle a expiré avant un clic
            await self._ask_position(ask, never_done, ask_missing)
            return
        ask.here = ask.here or nowhere
        asks = self._route_asks()
        if ask_missing and (ask.surface is None or ask.km is None):   # /routes garde ses valeurs par défaut
            token = str(max((int(k) for k in asks), default=0) + 1)
            asks[token] = (ask, never_done, ask_missing)
            while len(asks) > 20:   # quelques demandes en attente au plus
                asks.pop(next(iter(asks)))
            if ask.surface is None:
                text, buttons = _("Tu veux courir sur quoi ? 👟"), [
                    InlineKeyboardButton(SURFACE_LABELS["route"], callback_data=f"r:s:{token}:route"),
                    InlineKeyboardButton(SURFACE_LABELS["nature"], callback_data=f"r:s:{token}:nature"),
                    InlineKeyboardButton(SURFACE_LABELS["mixte"], callback_data=f"r:s:{token}:mixte")]
            else:
                text, buttons = _("Combien de km ? 📏"), [InlineKeyboardButton(f"{k} km", callback_data=f"r:k:{token}:{k}")
                                                       for k in ROUTE_KM_CHOICES]
            await message.reply_text(text, reply_markup=InlineKeyboardMarkup([buttons]))
            return
        await self._send_routes(message, ask, never_done)

    async def _on_route_button(self, update: Update, kind: str, token: str, value: str) -> None:
        query = update.callback_query
        ask, never_done, ask_missing = self._route_asks().pop(token, (None, False, False))
        if ask is None:
            await query.answer(_("Demande expirée, relance /newroute"))
            return
        await query.answer()
        if kind == "s" and value in SURFACES:
            ask.surface = value
            label = SURFACE_LABELS[value]
        else:
            ask.km = min(max(float(value), 2.0), 30.0)
            label = f"{value} km"
        try:
            await query.edit_message_text(f"{query.message.text} → {label}")
        except Exception:
            logger.debug("Choix de boucle : message non modifié", exc_info=True)
        await self._route_flow(query.message, ask, never_done, filled=True, ask_missing=ask_missing)

    async def _send_routes(self, message, ask: "commands.RouteAsk", never_done: bool) -> None:
        """Boucles autour du lieu demandé, tracées par Dora : un album de cartes, puis un album de fichiers GPX."""
        typing = asyncio.create_task(self._keep_typing(SimpleNamespace(effective_chat=message.chat)))
        home = settings.weather_locations[0] if settings.weather_locations else None
        position = self._recent_position()
        name = ""
        km = ask.km if ask.km is not None else commands.DEFAULT_ROUTE_KM
        surface = ask.surface or "mixte"
        request = {"distance_km": km, "count": 1 if never_done else 3, "surface": SURFACES[surface],
                   "never_done": never_done, "lang": settings.language}
        if ask.here:
            request["start"] = {"lat": position[0], "lon": position[1]}
            minutes = int((datetime.datetime.now(datetime.UTC) - position[2]).total_seconds() // 60)
            name = (_("ta position") if minutes < POSITION_AGE_SHOWN_MIN
                    else _("ta position d'il y a {minutes} min").format(minutes=minutes))
        elif ask.place:
            name, request["start"] = ask.place[0], {"lat": ask.place[1], "lon": ask.place[2]}
        elif ask.query:   # Dora trouve le lieu, de préférence près d'où est l'athlète, sinon de chez lui
            name, request["place"] = ask.query, ask.query
            if near := position[:2] if position else home[1:] if home else None:
                request["near"] = {"lat": near[0], "lon": near[1]}
        else:
            name, request["start"] = home[0], {"lat": home[1], "lon": home[2]}
        try:
            runs = await asyncio.to_thread(dreeve.get_all_runs) if never_done and settings.dreeve_enabled else []
            request["avoid_tracks"] = [r["encodedPolyline"] for r in runs if r.get("encodedPolyline")]

            def find():
                with dora.calls():
                    return dora.client().find_loops(include=("gpx", "png"), **request)
            result = await asyncio.to_thread(find)
        except NotFound:
            await self._push(_("Je trouve pas « {place} » sur la carte 🤔 Essaie avec la ville, "
                               "genre « bois de vincennes paris »").format(place=ask.query))
            return
        except Exception as e:
            if ask.here:   # le détail d'une erreur peut reprendre les coordonnées : jamais dans les journaux
                logger.error(f"Boucles en échec depuis la position partagée : {type(e).__name__} {getattr(e, 'status', '')}")
            else:
                logger.exception("Boucles en échec")
            result = None
        finally:
            typing.cancel()
        loops = result.loops if result else []
        if not loops:
            await self._push(_("J'ai pas réussi à tracer de boucle là, réessaie dans un moment 🥲"))
            return
        if result.place and not ask.here:
            name = result.place.name
        kind = {"route": _(" sur route"), "nature": _(" nature"), "mixte": ""}[surface]
        if never_done and loops[0].novelty is not None and loops[0].novelty < NEVER_DONE_MIN:
            intro = _("Pas trouvé de boucle{kind} 100 % inédite vers {place}, voilà la plus nouvelle 👇").format(kind=kind, place=name)
        else:
            intro = (_("Une boucle{kind} jamais faite depuis {place} 👀").format(kind=kind, place=name) if never_done
                     else _("{count} boucles{kind} de ~{km} km depuis {place} 👇").format(
                         count=len(loops), kind=kind, km=decimal(f"{km:g}"), place=name))
        if ask.session:   # distance et lieu tirés de l'agenda : on dit de quelle séance
            intro = commands.session_line(ask.session) + "\n" + intro
        await self._push(intro)
        maps = [base64.b64decode(lp.png_base64) for lp in loops]
        captions = [f"{i}. {lp.caption}" + (" · © OpenStreetMap" if i == 1 else "") for i, lp in enumerate(loops, 1)]
        gpx = [(base64.b64decode(lp.gpx_base64), _("boucle-{n}-{km}km.gpx").format(n=i, km=decimal(f"{lp.distance_km:.1f}")))
               for i, lp in enumerate(loops, 1)]
        try:
            if len(loops) == 1:
                await message.reply_photo(maps[0], caption=captions[0])
                await message.reply_document(gpx[0][0], filename=gpx[0][1])   # InputMediaDocument n'expose pas filename
            else:
                await message.reply_media_group([InputMediaPhoto(img, caption=c) for img, c in zip(maps, captions)])
                await message.reply_media_group([InputMediaDocument(data, filename=f) for data, f in gpx])
        except Exception:
            logger.exception("Envoi des boucles en échec")
            await self._push(_("Les boucles sont prêtes mais Telegram n'a pas voulu les prendre 🥲 Réessaie ?"))

    async def on_agenda(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        days = commands.parse_days(context.args or [])

        def build():
            today = datetime.datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0)
            events, __ = cs.list_events(today, today + datetime.timedelta(days=days))
            return commands.format_agenda(events, days)
        await self._command(update, build)

    async def on_form(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        def build():
            if not settings.dreeve_enabled:
                return _("Dreeve n'est pas configuré.")
            runs, today = dreeve.get_runs_since_weeks(4)
            return commands.format_form(dreeve.get_load(), runs, today)
        await self._command(update, build)

    async def on_last_runs(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        def build():
            if not settings.dreeve_enabled:
                return _("Dreeve n'est pas configuré.")
            return commands.format_last_runs(dreeve.get_recent_runs(5))
        await self._command(update, build)

    async def on_weather(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        def build() -> str:
            now = datetime.datetime.now(TZ)
            try:
                events = cs.list_events(now, now + datetime.timedelta(days=7))[0]
            except Exception as e:
                logger.warning(f"/weather : agenda illisible, météo des séances omise : {e}")
                events = []
            return commands.format_weather(weather.get_forecast_text(events))
        await self._command(update, build)

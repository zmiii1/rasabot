from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import langdetect
from langdetect import detect, detect_langs


class ActionDetectLanguage(Action):
    """Detect user's language and set slot accordingly"""
    
    def name(self) -> Text:
        return "action_detect_language"
    
    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get user's latest message
        user_message = tracker.latest_message.get('text', '')
        
        # Get language from metadata (set by custom component)
        metadata = tracker.latest_message.get('metadata', {})
        detected_lang = metadata.get('language', None)
        
        if not detected_lang and user_message:
            # Fallback detection if custom component didn't work
            try:
                lang_code = detect(user_message)
                lang_mapping = {
                    'id': 'indonesian',
                    'en': 'english',
                    'ms': 'indonesian',  # Treat Malay as Indonesian
                    'jw': 'indonesian',  # Treat Javanese as Indonesian
                }
                detected_lang = lang_mapping.get(lang_code, 'indonesian')
            except:
                detected_lang = 'indonesian'  # Default
        
        # Get current language slot
        current_lang = tracker.get_slot('user_language')
        
        # Only update if different or not set
        if current_lang != detected_lang:
            return [SlotSet("user_language", detected_lang)]
        
        return []


class ActionShowHotelFacilities(Action):
    def name(self) -> Text:
        return "action_show_hotel_facilities"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Check if user is asking about specific hotel or general facilities
        text = tracker.latest_message.get("text", "").lower()
        selected_hotel = tracker.get_slot("selected_hotel")
        
        # Determine which hotel user is asking about
        if "tanjung lesung beach resort" in text or "tanjung lesung resort" in text:
            dispatcher.utter_message(response="utter_hotel_facilities_tanjung_lesung")
        elif "kalicaa" in text:
            dispatcher.utter_message(response="utter_hotel_facilities_kalicaa")
        elif "ladda" in text:
            dispatcher.utter_message(response="utter_hotel_facilities_ladda")
        elif "lalassa" in text:
            dispatcher.utter_message(response="utter_hotel_facilities_lalassa")
        elif selected_hotel:
            # Use slot if available
            if selected_hotel == "tanjung_lesung":
                dispatcher.utter_message(response="utter_hotel_facilities_tanjung_lesung")
            elif selected_hotel == "kalicaa_villa":
                dispatcher.utter_message(response="utter_hotel_facilities_kalicaa")
            elif selected_hotel == "ladda_bay":
                dispatcher.utter_message(response="utter_hotel_facilities_ladda")
            elif selected_hotel == "lalassa_beach":
                dispatcher.utter_message(response="utter_hotel_facilities_lalassa")
        else:
            # Show general facilities for all hotels
            message = "🏨 **Fasilitas Hotel di Tanjung Lesung:**\n\nSetiap hotel memiliki fasilitas yang berbeda. Pilih hotel untuk melihat fasilitas spesifik:"
            buttons = [
                {"title": "🏖️ Fasilitas Tanjung Lesung Resort", "payload": '/ask_specific_facilities{"hotel":"tanjung_lesung"}'},
                {"title": "🏡 Fasilitas Kalicaa Villa", "payload": '/ask_specific_facilities{"hotel":"kalicaa_villa"}'},
                {"title": "🌊 Fasilitas Ladda Bay Village", "payload": '/ask_specific_facilities{"hotel":"ladda_bay"}'},
                {"title": "🏖️ Fasilitas Lalassa Beach Club", "payload": '/ask_specific_facilities{"hotel":"lalassa_beach"}'}
            ]
            dispatcher.utter_message(text=message, buttons=buttons)
        
        return []

# NEW ACTION: Location Information
class ActionShowLocationInfo(Action):
    def name(self) -> Text:
        return "action_show_location_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        text = tracker.latest_message.get("text", "").lower()
        
        # Determine if asking about general Tanjung Lesung or specific hotels
        if any(hotel in text for hotel in ["hotel", "resort", "kalicaa", "ladda", "lalassa"]):
            # Asking about hotel locations
            message = "📍 **Lokasi Hotel-Hotel Tanjung Lesung:**\n\n🏨 Semua hotel berada di:\n**(KEK) Kawasan Ekonomi Khusus Tanjung Lesung**\n\n🏖️ Tanjung Lesung Beach Resort\n🏡 Kalicaa Villa\n🌊 Ladda Bay Village\n🏖️ Lalassa Beach Club\n\n✈️ **Jarak dari Bandara:**\n📍 Dari Bandara Soekarno-Hatta (CGK): **3 jam perjalanan**\n\n🚗 **Akses Transportasi:**\n• Mobil pribadi/rental\n• Bus Damri (tersedia jadwal khusus)\n• Travel/shuttle service"
        else:
            # Asking about general Tanjung Lesung location
            message = "📍 **Lokasi Tanjung Lesung:**\n\n🗺️ **Alamat Lengkap:**\nTanjung Lesung Kav. Row 14 A, Kabupaten Pandeglang, Banten\n\n✈️ **Jarak dari Bandara:**\n📍 Dari Bandara Soekarno-Hatta (CGK): **3 jam perjalanan**\n\n🏖️ **Kawasan Wisata:**\nTanjung Lesung adalah kawasan wisata pantai yang terletak di ujung barat Pulau Jawa dengan pemandangan laut yang indah menghadap Selat Sunda."
        
        buttons = [
            {"title": "🚌 Info Transportasi", "payload": "/ask_transportation"},
            {"title": "📞 Hubungi untuk Arahan", "payload": "/call_hotline"},
            {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
        ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []

# FIXED: Kalicaa Pool Filter
class ActionFilterKalicaaPool(Action):
    def name(self) -> Text:
        return "action_filter_kalicaa_pool"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get pool preference
        entities = tracker.latest_message.get("entities", [])
        has_pool = None
        
        for entity in entities:
            if entity["entity"] == "has_pool":
                has_pool = entity["value"]
                break
        
        if has_pool == "yes":
            message = "🏊‍♂️ **Villa dengan Private Pool:**"
            buttons = [
                {"title": "🏊‍♂️ Villa Courtyard Pool - Rp 2.500.000", "payload": '/select_room_type{"room_type":"villa_courtyard_pool"}'},
                {"title": "🏝️ Villa Fiji 2 Pool - Rp 3.500.000", "payload": '/select_room_type{"room_type":"villa_fiji_2_pool"}'},
                {"title": "🌺 Villa Bora 2 Pool - Rp 3.200.000", "payload": '/select_room_type{"room_type":"villa_bora_2_pool"}'},
                {"title": "🏊‍♂️ Villa Courtyard 2 Pool - Rp 2.800.000", "payload": '/select_room_type{"room_type":"villa_courtyard_2_pool"}'},
                {"title": "🌺 Villa Bora 3 Pool - Rp 3.800.000", "payload": '/select_room_type{"room_type":"villa_bora_3_pool"}'},
                {"title": "🏝️ Villa Fiji 3 Pool - Rp 4.200.000", "payload": '/select_room_type{"room_type":"villa_fiji_3_pool"}'}
            ]
        elif has_pool == "no":
            message = "🏡 **Villa tanpa Private Pool:**"
            buttons = [
                {"title": "💜 Villa Ungu - Rp 1.800.000", "payload": '/select_room_type{"room_type":"villa_ungu"}'},
                {"title": "🌺 Villa Bora 3 No Pool - Rp 2.200.000", "payload": '/select_room_type{"room_type":"villa_bora_3_no_pool"}'},
                {"title": "🌺 Villa Bora 4 No Pool - Rp 2.400.000", "payload": '/select_room_type{"room_type":"villa_bora_4_no_pool"}'},
                {"title": "🌿 Villa Teras - Rp 2.000.000", "payload": '/select_room_type{"room_type":"villa_teras"}'}
            ]
        else:
            message = "🏊‍♂️ Pilih jenis villa yang Anda inginkan:"
            buttons = [
                {"title": "🏊‍♂️ Dengan Private Pool", "payload": '/filter_kalicaa_pool{"has_pool":"yes"}'},
                {"title": "🏡 Tanpa Private Pool", "payload": '/filter_kalicaa_pool{"has_pool":"no"}'}
            ]
        
        buttons.extend([
            {"title": "📋 Lihat Semua Villa", "payload": "/show_all_kalicaa_rooms"},
            {"title": "🔙 Kembali ke Kalicaa", "payload": '/select_hotel_kalicaa_villa'}
        ])
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []


class ActionShowHotelDetails(Action):
    def name(self) -> Text:
        return "action_show_hotel_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        user_lang = tracker.get_slot('user_language')
        
        # Get selected hotel from latest intent
        latest_intent = tracker.latest_message.get("intent", {}).get("name")
        selected_hotel = None
        
        # Map specific hotel selection intents to hotel values
        if latest_intent == "select_hotel_tanjung_lesung":
            selected_hotel = "tanjung_lesung"
        elif latest_intent == "select_hotel_kalicaa_villa":
            selected_hotel = "kalicaa_villa"
        elif latest_intent == "select_hotel_ladda_bay":
            selected_hotel = "ladda_bay"
        elif latest_intent == "select_hotel_lalassa_beach":
            selected_hotel = "lalassa_beach"
        else:
            # Fall back to entity or slot
            entities = tracker.latest_message.get("entities", [])
            for entity in entities:
                if entity["entity"] == "hotel_name":
                    selected_hotel = entity["value"]
                    break
            
            if not selected_hotel:
                selected_hotel = tracker.get_slot("selected_hotel")
        
        if selected_hotel == "tanjung_lesung":
            message = "🏖️ **Tanjung Lesung Beach Resort**\n\n💎 Pilih tipe cottage yang sesuai dengan kebutuhan Anda:"
            buttons = [
                {"title": "🏖️ Zamrud Cottage - Rp 1.200.000", "payload": '/select_room_type{"room_type":"zamrud_cottage"}'},
                {"title": "🌊 Mutiara Cottage - Rp 1.500.000", "payload": '/select_room_type{"room_type":"mutiara_cottage"}'},
                {"title": "💎 Berlian Cottage - Rp 2.000.000", "payload": '/select_room_type{"room_type":"berlian_cottage"}'},
                {"title": "🔙 Pilih Hotel Lain", "payload": "/ask_hotel_info"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
            
            
        elif selected_hotel == "kalicaa_villa":
            message = "🏡 **Kalicaa Villa**\n\n🏊‍♂️ Kalicaa memiliki berbagai villa dengan pilihan private pool dan non-pool. Pilih berdasarkan preferensi Anda:"
            buttons = [
                {"title": "🏊‍♂️ Villa dengan Private Pool", "payload": '/filter_kalicaa_pool{"has_pool":"yes"}'},
                {"title": "🏡 Villa tanpa Private Pool", "payload": '/filter_kalicaa_pool{"has_pool":"no"}'},
                {"title": "📋 Lihat Semua Villa", "payload": "/show_all_kalicaa_rooms"},
                {"title": "🔙 Pilih Hotel Lain", "payload": "/ask_hotel_info"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
            
        elif selected_hotel == "ladda_bay":
            message = "🌊 **Ladda Bay Village**\n\n🏘️ Pilih villa yang cocok untuk keluarga:"
            buttons = [
                {"title": "🏡 Viriya 1 - Rp 1.800.000", "payload": '/select_room_type{"room_type":"viriya_1"}'},
                {"title": "🏘️ Viriya 2 - Rp 2.200.000", "payload": '/select_room_type{"room_type":"viriya_2"}'},
                {"title": "🌅 Tara 1 - Rp 1.600.000", "payload": '/select_room_type{"room_type":"tara_1"}'},
                {"title": "🔙 Pilih Hotel Lain", "payload": "/ask_hotel_info"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
            
        elif selected_hotel == "lalassa_beach":
            message = "🏖️ **Lalassa Beach Club**\n\n🏕️ Pilihan akomodasi adventure:"
            buttons = [
                {"title": "📦 Container-Cabin - Rp 800.000", "payload": '/select_room_type{"room_type":"container_cabin"}'},
                {"title": "⛺ Campsite - Hub. Hotline", "payload": "/call_hotline"},
                {"title": "🔙 Pilih Hotel Lain", "payload": "/ask_hotel_info"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
            
        else:
            # Fallback to hotel selection
            message = "🏨 Silakan pilih hotel terlebih dahulu:"
            buttons = [
                {"title": "🏖️ Tanjung Lesung Beach Resort", "payload": '/select_hotel_tanjung_lesung'},
                {"title": "🏡 Kalicaa Villa", "payload": '/select_hotel_kalicaa_villa'},
                {"title": "🌊 Ladda Bay Village", "payload": '/select_hotel_ladda_bay'},
                {"title": "🏖️ Lalassa Beach Club", "payload": '/select_hotel_lalassa_beach'}
            ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return [SlotSet("selected_hotel", selected_hotel)]

class ActionCallHotline(Action):
    def name(self) -> Text:
        return "action_call_hotline"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        message = "📞 **Hubungi Tim Kami:**\n\n☎️ **Hotline:** (021) 123-4567\n📱 **WhatsApp:** +62 812-3456-7890\n📧 **Email:** info@tanjunglesung.com\n⏰ **Jam operasional:** 24/7\n\n👨‍💼 **Tim customer service kami siap membantu:**\n• Booking & reservasi\n• Info detail kamar & fasilitas\n• Paket special & promo\n• Request khusus"
        
        buttons = [
            {"title": "📞 Call Now", "url": "tel:+6221234567"},
            {"title": "💬 WhatsApp", "url": "https://wa.me/6281234567890"},
            {"title": "📧 Email", "url": "mailto:info@tanjunglesung.com"},
            {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
        ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []

class ActionBackToMenu(Action):
    def name(self) -> Text:
        return "action_back_to_menu"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(response="utter_greet")
        return []

class ActionSelectRoomType(Action):
    def name(self) -> Text:
        return "action_select_room_type"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get room type from entity
        entities = tracker.latest_message.get("entities", [])
        room_type = None
        
        for entity in entities:
            if entity["entity"] == "room_type":
                room_type = entity["value"]
                break
        
        hotel = tracker.get_slot("selected_hotel")
        
        # Updated room details with new Kalicaa villas
        room_details = {
            # Tanjung Lesung Beach Resort
            "zamrud_cottage": {
                "name": "Zamrud Cottage", 
                "price": "Rp 1.200.000/malam", 
                "capacity": "4 orang",
                "features": "• AC • TV • Private bathroom • Mini fridge"
            },
            "mutiara_cottage": {
                "name": "Mutiara Cottage", 
                "price": "Rp 1.500.000/malam", 
                "capacity": "6 orang",
                "features": "• AC • TV • Private bathroom • Mini fridge • Sea view"
            },
            "berlian_cottage": {
                "name": "Berlian Cottage", 
                "price": "Rp 2.000.000/malam", 
                "capacity": "8 orang",
                "features": "• AC • TV • Private bathroom • Mini fridge • Sea view • Balcony"
            },
            
            # Kalicaa Villa - With Private Pool
            "villa_courtyard_pool": {
                "name": "Villa Courtyard Pool", 
                "price": "Rp 2.500.000/malam", 
                "capacity": "6 orang",
                "features": "• Private pool • AC • Kitchen • WiFi • Garden view"
            },
            "villa_fiji_2_pool": {
                "name": "Villa Fiji 2 Pool", 
                "price": "Rp 3.500.000/malam", 
                "capacity": "8 orang",
                "features": "• 2 Private pools • Luxury interior • Full kitchen • Beachfront"
            },
            "villa_bora_2_pool": {
                "name": "Villa Bora 2 Pool", 
                "price": "Rp 3.200.000/malam", 
                "capacity": "6 orang",
                "features": "• 2 Private pools • Modern design • Full kitchen • Sea view"
            },
            "villa_courtyard_2_pool": {
                "name": "Villa Courtyard 2 Pool", 
                "price": "Rp 2.800.000/malam", 
                "capacity": "8 orang",
                "features": "• 2 Private pools • Spacious • Kitchen • Garden"
            },
            "villa_bora_3_pool": {
                "name": "Villa Bora 3 Pool", 
                "price": "Rp 3.800.000/malam", 
                "capacity": "10 orang",
                "features": "• 3 Private pools • Luxury • Full kitchen • Beach access"
            },
            "villa_fiji_3_pool": {
                "name": "Villa Fiji 3 Pool", 
                "price": "Rp 4.200.000/malam", 
                "capacity": "12 orang",
                "features": "• 3 Private pools • Presidential suite • Full amenities"
            },
            
            # Kalicaa Villa - No Private Pool
            "villa_ungu": {
                "name": "Villa Ungu", 
                "price": "Rp 1.800.000/malam", 
                "capacity": "4 orang",
                "features": "• AC • Kitchenette • WiFi • Garden view"
            },
            "villa_bora_3_no_pool": {
                "name": "Villa Bora 3 No Pool", 
                "price": "Rp 2.200.000/malam", 
                "capacity": "6 orang",
                "features": "• AC • Full kitchen • WiFi • Terrace"
            },
            "villa_bora_4_no_pool": {
                "name": "Villa Bora 4 No Pool", 
                "price": "Rp 2.400.000/malam", 
                "capacity": "8 orang",
                "features": "• AC • Full kitchen • WiFi • Spacious living room"
            },
            "villa_teras": {
                "name": "Villa Teras", 
                "price": "Rp 2.000.000/malam", 
                "capacity": "4 orang",
                "features": "• Terrace • AC • Kitchen • WiFi • Mountain view"
            },
            
            # Ladda Bay Village
            "viriya_1": {
                "name": "Viriya 1", 
                "price": "Rp 1.800.000/malam", 
                "capacity": "5 orang",
                "features": "• AC • Traditional design • Garden view • Kitchen"
            },
            "viriya_2": {
                "name": "Viriya 2", 
                "price": "Rp 2.200.000/malam", 
                "capacity": "6 orang",
                "features": "• AC • Modern design • Sea view • Full kitchen"
            },
            "tara_1": {
                "name": "Tara 1", 
                "price": "Rp 1.600.000/malam", 
                "capacity": "4 orang",
                "features": "• AC • Cozy interior • Garden view • Kitchenette"
            },
            
            # Lalassa Beach Club
            "container_cabin": {
                "name": "Container-Cabin", 
                "price": "Rp 800.000/malam", 
                "capacity": "2 orang",
                "features": "• Unique container design • AC • Adventure experience"
            }
        }
        
        if room_type in room_details:
            room_info = room_details[room_type]
            message = f"✅ **{room_info['name']}**\n\n💰 **Harga:** {room_info['price']}\n👥 **Kapasitas:** {room_info['capacity']}\n\n🏨 **Fasilitas:**\n{room_info['features']}\n\n🎯 **Siap untuk booking?**"
            
            buttons = [
                {"title": "🛒 Book Now", "payload": "/book_now"},
                {"title": "📞 Hubungi Hotline", "payload": "/call_hotline"},  
                {"title": "🔙 Lihat Kamar Lain", "payload": f'/select_hotel_{hotel}' if hotel else "/ask_hotel_info"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
        else:
            message = "Maaf, tipe kamar tidak ditemukan. Silakan pilih kembali."
            buttons = [
                {"title": "🏨 Pilih Hotel", "payload": "/ask_hotel_info"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return [SlotSet("selected_room", room_type)]

class ActionFilterByBudget(Action):
    def name(self) -> Text:
        return "action_filter_by_budget"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get budget preference
        entities = tracker.latest_message.get("entities", [])
        budget_range = None
        
        for entity in entities:
            if entity["entity"] == "budget_range":
                budget_range = entity["value"]
                break
        
        if budget_range == "budget":
            message = "💸 **Villa Budget-Friendly (< Rp 2M):**"
            buttons = [
                {"title": "🌿 Villa Teras - Rp 2.000.000", "payload": '/select_room_type{"room_type":"villa_teras"}'},
                {"title": "🏊‍♂️ Villa Garden - Rp 1.800.000", "payload": '/select_room_type{"room_type":"villa_garden"}'},
                {"title": "🌺 Villa Santai - Rp 1.600.000", "payload": '/select_room_type{"room_type":"villa_santai"}'}
            ]
        elif budget_range == "mid_range":
            message = "💎 **Villa Premium (Rp 2-3M):**"
            buttons = [
                {"title": "🏊‍♂️ Villa Courtyard Pool - Rp 2.500.000", "payload": '/select_room_type{"room_type":"villa_courtyard"}'},
                {"title": "🌊 Villa Seaview - Rp 2.800.000", "payload": '/select_room_type{"room_type":"villa_seaview"}'},
                {"title": "🌴 Villa Paradise - Rp 2.600.000", "payload": '/select_room_type{"room_type":"villa_paradise"}'}
            ]
        elif budget_range == "luxury":
            message = "👑 **Villa Luxury (> Rp 3M):**"
            buttons = [
                {"title": "🏝️ Villa Fiji 2 Pool - Rp 3.500.000", "payload": '/select_room_type{"room_type":"villa_fiji"}'},
                {"title": "🏰 Presidential Villa - Rp 5.000.000", "payload": '/select_room_type{"room_type":"presidential_villa"}'},
                {"title": "👑 Royal Suite - Rp 4.200.000", "payload": '/select_room_type{"room_type":"royal_suite"}'}
            ]
        else:
            message = "💰 Pilih budget range Anda:"
            buttons = [
                {"title": "💸 Under 2M", "payload": '/filter_by_budget{"budget_range":"budget"}'},
                {"title": "💎 2-3M", "payload": '/filter_by_budget{"budget_range":"mid_range"}'},
                {"title": "👑 3M+", "payload": '/filter_by_budget{"budget_range":"luxury"}'}
            ]
        
        buttons.extend([
            {"title": "📋 Lihat Semua Villa", "payload": "/show_all_kalicaa_rooms"},
            {"title": "🔙 Kembali ke Kalicaa", "payload": '/select_hotel_kalicaa_villa'}
        ])
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return [SlotSet("budget_preference", budget_range)]



class ActionShowAllKalicaaRooms(Action):
    def name(self) -> Text:
        return "action_show_all_kalicaa_rooms"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        message = "🏡 **Semua Villa di Kalicaa Villa:**\n\n🏊‍♂️ **Dengan Private Pool:**\n• Villa Courtyard Pool - Rp 2.500.000\n• Villa Fiji 2 Pool - Rp 3.500.000\n• Villa Bora 2 Pool - Rp 3.200.000\n• Villa Courtyard 2 Pool - Rp 2.800.000\n• Villa Bora 3 Pool - Rp 3.800.000\n• Villa Fiji 3 Pool - Rp 4.200.000\n\n🏡 **Tanpa Private Pool:**\n• Villa Ungu - Rp 1.800.000\n• Villa Bora 3 No Pool - Rp 2.200.000\n• Villa Bora 4 No Pool - Rp 2.400.000\n• Villa Teras - Rp 2.000.000"
        
        buttons = [
            {"title": "🏊‍♂️ Filter dengan Pool", "payload": '/filter_kalicaa_pool{"has_pool":"yes"}'},
            {"title": "🏡 Filter tanpa Pool", "payload": '/filter_kalicaa_pool{"has_pool":"no"}'},
            {"title": "🌐 Website Detail", "url": "https://tanjunglesung.com/kalicaa-villa"},
            {"title": "🔙 Kembali", "payload": '/select_hotel_kalicaa_villa'}
        ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []

# Offering Actions
class ActionShowDiscountFlyer(Action):
    def name(self) -> Text:
        return "action_show_discount_flyer"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(
            text="🎉 **PROMO SPESIAL BULAN INI!** 🎉\n\n💰 **Diskon hingga 30%** untuk semua tipe kamar\n📅 **Valid sampai akhir bulan**\n🎁 **Gratis upgrade room** (subject to availability)\n⭐ **Bonus breakfast** untuk 2 orang\n🏊‍♂️ **Akses gratis** ke semua fasilitas\n\n🔥 **Syarat & Ketentuan:**\n• Minimal menginap 2 malam\n• Booking sebelum tanggal 31\n• Tidak berlaku pada peak season",
            buttons=[
                {"title": "🛒 Book Sekarang", "payload": "/book_now"},
                {"title": "📞 Tanya Detail Promo", "payload": "/call_hotline"},
                {"title": "🏨 Lihat Hotel", "payload": "/ask_hotel_info"},
                {"title": "🔙 Kembali ke Offering", "payload": "/ask_offerings"}
            ]
        )
        return []

class ActionRedirectToWatersport(Action):
    def name(self) -> Text:
        return "action_redirect_to_watersport"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(
            text="🏄‍♂️ **Water Sport Activities** 🏄‍♂️\n\n🌊 **Aktivitas Tersedia:**\n🍌 **Banana Boat** - Rp 75.000/orang\n🏄‍♂️ **Jet Ski** - Rp 150.000/15 menit\n🤿 **Snorkeling** - Rp 100.000/orang\n🚤 **Speed Boat** - Rp 200.000/trip\n🎣 **Fishing Trip** - Rp 300.000/orang\n🛟 **Donut Boat** - Rp 60.000/orang\n\n✅ **Sudah termasuk:**\n• Peralatan lengkap\n• Guide berpengalaman\n• Life jacket\n• Asuransi keselamatan",
            buttons=[
                {"title": "📞 Reservasi & Info Detail", "payload": "/call_hotline"},
                {"title": "🌐 Lihat Activities", "url": "https://tanjunglesung.com/activities"},
                {"title": "🔙 Kembali ke Offering", "payload": "/ask_offerings"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
        )
        return []

class ActionShowTripOptions(Action):
    def name(self) -> Text:
        return "action_show_trip_options"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(
            text="🏝️ **Trip Island Adventures** 🏝️\n\n✨ **Pilihan Trip Menarik:**\n\n🌊 **Island Hopping** - Rp 350.000/orang\n   (3 pulau dalam 1 hari + makan siang)\n\n🐢 **Turtle Conservation Tour** - Rp 250.000/orang\n   (Edukasi + interaksi dengan penyu)\n\n🌅 **Sunset Cruise** - Rp 200.000/orang\n   (Romantic evening trip)\n\n🎣 **Fishing Trip** - Rp 300.000/orang\n   (Half day fishing + peralatan)\n\n🏛️ **Cultural Village Tour** - Rp 150.000/orang\n   (Wisata budaya lokal)\n\n🌿 **Mangrove Exploration** - Rp 175.000/orang\n   (Eksplorasi hutan mangrove)\n\n💎 **Semua paket include:**\n• Guide profesional\n• Transportasi\n• Refreshment\n• Dokumentasi",
            buttons=[
                {"title": "📞 Reservasi & Info Detail", "payload": "/call_hotline"},
                {"title": "🔙 Kembali ke Offering", "payload": "/ask_offerings"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
        )
        return []

class ActionRedirectToReservation(Action):
    def name(self) -> Text:
        return "action_redirect_to_reservation"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(
            text="🌐 **Booking Online**\n\n🎯 **Langkah mudah untuk booking:**\n1️⃣ Klik tombol 'Buka Halaman Reservasi'\n2️⃣ Pilih tanggal check-in & check-out\n3️⃣ Pilih jumlah tamu\n4️⃣ Pilih tipe kamar\n5️⃣ Isi data pribadi\n6️⃣ Lakukan pembayaran\n\n💡 **Atau hubungi hotline untuk bantuan booking langsung!**",
            buttons=[
                {"title": "🔗 Buka Halaman Reservasi", "url": "https://tanjunglesung.com/reservation"},
                {"title": "📞 Bantuan Booking", "payload": "/call_hotline"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
        )
        return []


class ActionContactHotline(Action):
    def name(self) -> Text:
        return "action_contact_hotline"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(
            text="📞 **Hubungi Tim Kami:**\n\n☎️ Hotline: (021) 123-4567\n📧 Email: info@tanjunglesung.com\n📱 WhatsApp: +62 812-3456-7890\n🕐 Jam operasional: 24/7\n\nTim customer service kami siap membantu Anda! 😊"
        )
        return []

# Additional placeholder actions
class ActionRedirectToMicePage(Action):
    def name(self) -> Text:
        return "action_redirect_to_mice_page"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(
            text="🏢 **MICE (Meeting, Incentive, Conference, Exhibition)**\n\nUntuk informasi lengkap tentang fasilitas meeting dan capacity, silakan kunjungi halaman MICE kami.",
            buttons=[
                {"title": "🌐 Halaman MICE", "url": "https://tanjunglesung.com/mice"},
                {"title": "📞 Hubungi Hotline", "payload": "/more_details"}
            ]
        )
        return []


class ActionHandleComplaint(Action):
    def name(self) -> Text:
        return "action_handle_complaint"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        message = "😔 **Mohon Maaf atas Ketidaknyamanan Anda**\n\n🏨 Untuk masalah fasilitas kamar seperti:\n• WiFi tidak berfungsi\n• Lampu/listrik bermasalah\n• Air tidak mengalir\n• AC tidak dingin\n• Masalah lainnya\n\n👨‍💼 **Silakan hubungi Customer Service Hotel** yang bertugas di front desk/receptionist untuk penanganan segera:\n\n📞 **CS Onsite (24 Jam):**\n☎️ Front Desk: (0253) 801-0001\n📞 Receptionist: (0253) 801-0002\n\n💬 **Atau tekan tombol di bawah untuk bantuan langsung:**"
        
        buttons = [
            {"title": "📞 Hubungi Front Desk", "url": "tel:+62253801001"},
            {"title": "📱 WhatsApp Hotel", "url": "https://wa.me/6281234567890?text=Halo, saya butuh bantuan untuk masalah di kamar"},
            {"title": "📧 Email Complaint", "url": "mailto:complaint@tanjunglesung.com"},
            {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
        ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []
    
class ActionHandleUserFrustration(Action):
    def name(self) -> Text:
        return "action_handle_user_frustration"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        message = "😊 **Maaf jika saya kurang membantu!**\n\n🤖 Saya masih belajar untuk melayani Anda dengan lebih baik. \n\n👨‍💼 **Untuk bantuan yang lebih personal**, silakan hubungi tim customer service kami yang siap membantu 24/7:\n\n📞 **Bantuan Langsung:**\n☎️ Hotline: (021) 123-4567\n📱 WhatsApp: +62 812-3456-7890\n📧 Email: help@tanjunglesung.com\n\n💡 **Atau coba tanyakan dengan cara lain:**\n• \"Info hotel Kalicaa Villa\"\n• \"Harga kamar Tanjung Lesung\"\n• \"Fasilitas Lalassa Beach\"\n\n🙏 Terima kasih atas kesabaran Anda!"
        
        buttons = [
            {"title": "📞 Bicara dengan Manusia", "payload": "/call_hotline"},
            {"title": "💬 Chat WhatsApp", "url": "https://wa.me/6281234567890"},
            {"title": "🔄 Coba Lagi", "payload": "/back_to_menu"},
            {"title": "❓ Bantuan FAQ", "payload": "/help_faq"}
        ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []


class ActionSetGatheringContext(Action):
    def name(self) -> Text:
        return "action_set_gathering_context"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        return [SlotSet("gathering_context", "family_gathering")]

class ActionHandleGatheringPriceFollowup(Action):
    def name(self) -> Text:
        return "action_handle_gathering_price_followup"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message(response="utter_gathering_price_inquiry")
        return []
    
# Additional actions for Family Gathering and Meeting Room flows

class ActionShowFamilyPackageDetails(Action):
    def name(self) -> Text:
        return "action_show_family_package_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        latest_intent = tracker.latest_message.get("intent", {}).get("name")
        
        if latest_intent == "select_family_package":
            # Get package info from entities or determine from button payload
            entities = tracker.latest_message.get("entities", [])
            package_type = None
            
            for entity in entities:
                if entity["entity"] == "package_duration":
                    package_type = entity["value"]
                    break
            
            # If no entity, determine from previous context or default
            if not package_type:
                package_type = "one_day"  # default
            
            if package_type == "one_day":
                message = "☀️ **Paket One Day Family Gathering**\n\n⏰ **Durasi:** 8 jam (09.00 - 17.00)\n👥 **Kapasitas:** 20-50 orang\n\n📋 **Paket Include:**\n🍽️ Welcome drink + 2x coffee break\n🥘 Lunch buffet menu Indonesia\n🎯 Games & team building activities\n🏊‍♂️ Akses kolam renang\n🎵 Sound system\n📸 Dokumentasi\n🏞️ Venue indoor/outdoor\n\n💰 **Harga mulai dari Rp 150.000/orang**\n(Minimal 20 orang)"
                
            elif package_type == "full_day":
                message = "🌅 **Paket Full Day Family Gathering**\n\n⏰ **Durasi:** 12 jam (08.00 - 20.00)\n👥 **Kapasitas:** 20-100 orang\n\n📋 **Paket Include:**\n🍽️ Welcome drink + 3x coffee break\n🥘 Lunch + dinner buffet\n🎯 Full day activities & games\n🏊‍♂️ Akses semua fasilitas\n🎵 Sound system + MC\n📸 Dokumentasi profesional\n🏞️ Venue indoor/outdoor\n🎁 Doorprize & souvenir\n\n💰 **Harga mulai dari Rp 250.000/orang**\n(Minimal 20 orang)"
                
            else:  # long_stay
                message = "🏨 **Paket Long Stay Family Gathering**\n\n⏰ **Durasi:** 2 hari 1 malam\n👥 **Kapasitas:** 15-80 orang\n\n📋 **Paket Include:**\n🏨 Akomodasi 1 malam\n🍽️ 3x meals + coffee break\n🎯 2 hari full activities\n🏊‍♂️ Akses semua fasilitas\n🎵 Sound system + MC\n📸 Dokumentasi profesional\n🏞️ Multiple venues\n🎁 Welcome package\n🚌 Transport koordinasi\n\n💰 **Harga mulai dari Rp 450.000/orang**\n(Minimal 15 orang)"
            
            buttons = [
                {"title": "📞 Konsultasi & Booking", "payload": "/call_hotline"},
                {"title": "💬 Chat WhatsApp", "url": "https://wa.me/6281234567890"},
                {"title": "📧 Email Inquiry", "url": "mailto:info@tanjunglesung.com"},
                {"title": "🔙 Pilih Paket Lain", "payload": "/ask_family_gathering"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
            
            dispatcher.utter_message(text=message, buttons=buttons)
            
        return []

class ActionShowMeetingPackageDetails(Action):
    def name(self) -> Text:
        return "action_show_meeting_package_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        latest_intent = tracker.latest_message.get("intent", {}).get("name")
        
        if latest_intent == "select_meeting_package":
            # Get package info from entities
            entities = tracker.latest_message.get("entities", [])
            package_type = None
            
            for entity in entities:
                if entity["entity"] == "meeting_duration":
                    package_type = entity["value"]
                    break
            
            if not package_type:
                package_type = "half_day"  # default
            
            if package_type == "half_day":
                message = "🕐 **Paket Half Day Meeting**\n\n⏰ **Durasi:** 4 jam (08.00-12.00 atau 13.00-17.00)\n👥 **Kapasitas:** 10-40 orang\n\n📋 **Fasilitas Include:**\n🏢 Meeting room ber-AC\n📽️ Proyektor & layar\n🎙️ Sound system & mic\n📋 Whiteboard & flipchart\n💻 WiFi unlimited\n☕ 1x coffee break\n🍽️ Lunch (pilih waktu)\n📁 Writing kit\n💧 Air mineral\n\n💰 **Harga mulai dari Rp 125.000/orang**\n(Minimal 10 orang)\n\n🏨 **Pilihan Venue:**\n• Meeting Room Tanjung Lesung\n• Meeting Room Kalicaa Villa\n• Meeting Room Lalassa"
                
            else:  # full_day
                message = "🕘 **Paket Full Day Meeting**\n\n⏰ **Durasi:** 8 jam (08.00-17.00)\n👥 **Kapasitas:** 10-60 orang\n\n📋 **Fasilitas Include:**\n🏢 Meeting room ber-AC\n📽️ Proyektor & layar HD\n🎙️ Sound system professional\n📋 Whiteboard & flipchart\n💻 WiFi unlimited\n☕ 2x coffee break\n🍽️ Lunch buffet\n📁 Complete writing kit\n💧 Air mineral unlimited\n📸 Dokumentasi meeting\n🎁 Welcome package\n\n💰 **Harga mulai dari Rp 200.000/orang**\n(Minimal 10 orang)\n\n🏨 **Pilihan Venue:**\n• Grand Meeting Room Tanjung Lesung\n• Executive Room Kalicaa Villa\n• Conference Hall Lalassa\n\n🎯 **Add-on Services:**\n• Team building activities\n• Outdoor meeting setup\n• Live streaming support"
            
            buttons = [
                {"title": "📞 Konsultasi & Booking", "payload": "/call_hotline"},
                {"title": "🌐 Info Kapasitas Detail", "url": "https://tanjunglesung.com/mice"},
                {"title": "💬 Chat WhatsApp", "url": "https://wa.me/6281234567890"},
                {"title": "🔙 Pilih Paket Lain", "payload": "/ask_meeting_room"},
                {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
            ]
            
            dispatcher.utter_message(text=message, buttons=buttons)
            
        return []

# Enhanced Corporate Gathering Action
class ActionShowCorporateGatheringDetails(Action):
    def name(self) -> Text:
        return "action_show_corporate_gathering_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        message = "🏢 **Corporate Gathering & Team Building**\n\n🎯 **Paket Lengkap untuk Perusahaan:**\n\n📋 **What's Included:**\n🏢 Meeting room ber-AC\n🍽️ Catering & coffee break\n🎯 Team building activities\n🏃‍♂️ Outbound equipment\n🎵 Sound system professional\n📸 Dokumentasi lengkap\n🎁 Welcome package\n🚌 Transport koordinasi (opsional)\n\n⏰ **Pilihan Durasi:**\n• Half Day (4 jam) - Rp 175.000/orang\n• Full Day (8 jam) - Rp 275.000/orang\n• 2D1N Package - Rp 450.000/orang\n\n👥 **Kapasitas:** 15-150 orang\n\n🎪 **Aktivitas Pilihan:**\n• Leadership games\n• Problem solving challenges\n• Communication training\n• Fun outdoor activities\n• Cultural performances\n\n💼 **Cocok untuk:**\n• Company retreat\n• Annual gathering\n• Team building\n• Training & workshop\n• Launching event"
        
        buttons = [
            {"title": "📞 Konsultasi Corporate", "payload": "/call_hotline"},
            {"title": "📧 Proposal Request", "url": "mailto:corporate@tanjunglesung.com"},
            {"title": "💬 WhatsApp Corporate", "url": "https://wa.me/6281234567890?text=Halo, saya butuh info corporate gathering"},
            {"title": "🌐 Corporate Brochure", "url": "https://tanjunglesung.com/corporate"},
            {"title": "🏠 Menu Utama", "payload": "/back_to_menu"}
        ]
        
        dispatcher.utter_message(text=message, buttons=buttons)
        return []
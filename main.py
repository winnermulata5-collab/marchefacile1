import os
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import StringProperty, ListProperty
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.image import AsyncImage
from kivy.metrics import dp
from kivy.utils import platform

import firebase_client as fb

KV = r"""
ScreenManager:
    LoginScreen:
    RegisterScreen:
    HomeScreen:
    AddProductScreen:
    EditProductScreen:
    ProfileScreen:
    MessageScreen:
    DirectoryScreen:

<LoginScreen>:
    name: "login"
    BoxLayout:
        orientation: "vertical"
        padding: dp(18)
        spacing: dp(10)
        Label:
            text: "[b]MARCHÉ FACILE[/b]\\nConnexion"
            markup: True
            font_size: "24sp"
        TextInput:
            id: email
            hint_text: "Adresse e-mail"
            multiline: False
            size_hint_y: None
            height: dp(48)
        TextInput:
            id: password
            hint_text: "Mot de passe"
            password: True
            multiline: False
            size_hint_y: None
            height: dp(48)
        Label:
            id: status
            text: ""
            size_hint_y: None
            height: dp(48)
        Button:
            text: "Se connecter"
            size_hint_y: None
            height: dp(48)
            on_release: root.do_login()
        Button:
            text: "Créer un compte"
            size_hint_y: None
            height: dp(48)
            on_release: app.root.current = "register"

<RegisterScreen>:
    name: "register"
    BoxLayout:
        orientation: "vertical"
        padding: dp(18)
        spacing: dp(9)
        Label:
            text: "[b]Créer un compte[/b]"
            markup: True
            font_size: "23sp"
        TextInput:
            id: name
            hint_text: "Nom affiché"
            multiline: False
            size_hint_y: None
            height: dp(46)
        TextInput:
            id: email
            hint_text: "Adresse e-mail"
            multiline: False
            size_hint_y: None
            height: dp(46)
        TextInput:
            id: password
            hint_text: "Mot de passe (6 caractères minimum)"
            password: True
            multiline: False
            size_hint_y: None
            height: dp(46)
        Label:
            id: status
            text: ""
            size_hint_y: None
            height: dp(48)
        Button:
            text: "Créer mon compte"
            size_hint_y: None
            height: dp(48)
            on_release: root.do_register()
        Button:
            text: "Retour"
            size_hint_y: None
            height: dp(44)
            on_release: app.root.current = "login"

<HomeScreen>:
    name: "home"
    BoxLayout:
        orientation: "vertical"
        padding: dp(10)
        spacing: dp(7)
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            Label:
                text: "[b]MARCHÉ FACILE[/b]"
                markup: True
                font_size: "21sp"
            Button:
                text: "Vendeurs"
                size_hint_x: None
                width: dp(95)
                on_release: app.root.current = "directory"
            Button:
                text: "Profil"
                size_hint_x: None
                width: dp(75)
                on_release: app.root.current = "profile"
        TextInput:
            id: search
            hint_text: "Rechercher..."
            multiline: False
            size_hint_y: None
            height: dp(44)
            on_text: root.show_products()
        Spinner:
            id: category
            text: "Toutes les catégories"
            values: ["Toutes les catégories", "Électronique", "Vêtements", "Maison", "Alimentation", "Autres"]
            size_hint_y: None
            height: dp(44)
            on_text: root.show_products()
        ScrollView:
            GridLayout:
                id: products
                cols: 1
                spacing: dp(7)
                size_hint_y: None
                height: self.minimum_height
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            spacing: dp(7)
            Button:
                text: "Publier"
                on_release: app.root.current = "add"
            Button:
                text: "Actualiser"
                on_release: root.load_products()

<AddProductScreen>:
    name: "add"
    BoxLayout:
        orientation: "vertical"
        padding: dp(14)
        spacing: dp(8)
        Label:
            text: "[b]Nouvelle annonce[/b]"
            markup: True
            font_size: "22sp"
            size_hint_y: None
            height: dp(42)
        TextInput:
            id: title
            hint_text: "Nom du produit"
            multiline: False
            size_hint_y: None
            height: dp(45)
        Spinner:
            id: category
            text: "Choisir une catégorie"
            values: ["Électronique", "Vêtements", "Maison", "Alimentation", "Autres"]
            size_hint_y: None
            height: dp(44)
        TextInput:
            id: price
            hint_text: "Prix en USD"
            input_filter: "float"
            multiline: False
            size_hint_y: None
            height: dp(45)
        TextInput:
            id: description
            hint_text: "Description"
            size_hint_y: None
            height: dp(90)
        BoxLayout:
            size_hint_y: None
            height: dp(46)
            Button:
                text: "Choisir une photo"
                on_release: root.choose_image()
            Label:
                id: photo_name
                text: "Aucune photo"
                shorten: True
        Image:
            id: preview
            source: ""
            size_hint_y: None
            height: dp(125) if self.source else dp(0)
            allow_stretch: True
            keep_ratio: True
        Label:
            id: status
            text: ""
            size_hint_y: None
            height: dp(44)
        Button:
            text: "Publier l'annonce"
            size_hint_y: None
            height: dp(48)
            on_release: root.publish()
        Button:
            text: "Retour au catalogue"
            size_hint_y: None
            height: dp(44)
            on_release: app.root.current = "home"

<EditProductScreen>:
    name: "edit"
    BoxLayout:
        orientation: "vertical"
        padding: dp(14)
        spacing: dp(8)
        Label:
            text: "[b]Modifier mon annonce[/b]"
            markup: True
            font_size: "22sp"
            size_hint_y: None
            height: dp(42)
        TextInput:
            id: title
            hint_text: "Nom du produit"
            multiline: False
            size_hint_y: None
            height: dp(45)
        Spinner:
            id: category
            text: "Choisir une catégorie"
            values: ["Électronique", "Vêtements", "Maison", "Alimentation", "Autres"]
            size_hint_y: None
            height: dp(44)
        TextInput:
            id: price
            hint_text: "Prix en USD"
            input_filter: "float"
            multiline: False
            size_hint_y: None
            height: dp(45)
        TextInput:
            id: description
            hint_text: "Description"
            size_hint_y: None
            height: dp(90)
        Label:
            id: status
            text: ""
            size_hint_y: None
            height: dp(42)
        Button:
            text: "Enregistrer les modifications"
            size_hint_y: None
            height: dp(48)
            on_release: root.save_changes()
        Button:
            text: "Annuler"
            size_hint_y: None
            height: dp(44)
            on_release: app.root.current = "home"

<ProfileScreen>:
    name: "profile"
    BoxLayout:
        orientation: "vertical"
        padding: dp(16)
        spacing: dp(8)
        Label:
            text: "[b]Mon profil vendeur[/b]"
            markup: True
            font_size: "22sp"
            size_hint_y: None
            height: dp(42)
        TextInput:
            id: display_name
            hint_text: "Nom affiché / nom de boutique"
            multiline: False
            size_hint_y: None
            height: dp(46)
        TextInput:
            id: phone
            hint_text: "Téléphone (facultatif)"
            multiline: False
            size_hint_y: None
            height: dp(46)
        TextInput:
            id: city
            hint_text: "Ville"
            multiline: False
            size_hint_y: None
            height: dp(46)
        Label:
            id: profile_status
            text: ""
            size_hint_y: None
            height: dp(42)
        Button:
            text: "Enregistrer mon profil"
            size_hint_y: None
            height: dp(48)
            on_release: root.save_profile()
        Button:
            text: "Ouvrir la messagerie"
            size_hint_y: None
            height: dp(48)
            on_release: app.root.current = "messages"
        Button:
            text: "Déconnexion"
            size_hint_y: None
            height: dp(48)
            on_release: app.logout()
        Button:
            text: "Retour au catalogue"
            size_hint_y: None
            height: dp(44)
            on_release: app.root.current = "home"

<MessageScreen>:
    name: "messages"
    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(7)
        Label:
            text: "[b]Messagerie acheteur / vendeur[/b]"
            markup: True
            font_size: "21sp"
            size_hint_y: None
            height: dp(42)
        TextInput:
            id: receiver
            hint_text: "UID Firebase du vendeur ou acheteur"
            multiline: False
            size_hint_y: None
            height: dp(44)
        BoxLayout:
            size_hint_y: None
            height: dp(42)
            spacing: dp(6)
            Button:
                text: "Charger la conversation"
                on_release: root.load_conversation()
            Button:
                text: "Actualiser"
                on_release: root.load_conversation()
        ScrollView:
            do_scroll_x: False
            GridLayout:
                id: conversation
                cols: 1
                spacing: dp(5)
                size_hint_y: None
                height: self.minimum_height
        TextInput:
            id: body
            hint_text: "Écris ton message..."
            size_hint_y: None
            height: dp(78)
        Label:
            id: status
            text: "Saisis l'UID de l'autre personne pour ouvrir la conversation."
            size_hint_y: None
            height: dp(38)
        Button:
            text: "Envoyer le message"
            size_hint_y: None
            height: dp(48)
            on_release: root.send()
        Button:
            text: "Retour au catalogue"
            size_hint_y: None
            height: dp(42)
            on_release: app.root.current = "home"

<DirectoryScreen>:
    name: "directory"
    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(7)
        Label:
            text: "[b]Annuaire des vendeurs[/b]"
            markup: True
            font_size: "21sp"
            size_hint_y: None
            height: dp(42)
        TextInput:
            id: search
            hint_text: "Rechercher par nom ou ville..."
            multiline: False
            size_hint_y: None
            height: dp(45)
            on_text: root.filter_sellers()
        Label:
            id: status
            text: "Recherche des vendeurs..."
            size_hint_y: None
            height: dp(35)
        ScrollView:
            GridLayout:
                id: sellers
                cols: 1
                spacing: dp(7)
                size_hint_y: None
                height: self.minimum_height
        BoxLayout:
            size_hint_y: None
            height: dp(46)
            Button:
                text: "Actualiser"
                on_release: root.load_sellers()
            Button:
                text: "Retour"
                on_release: app.root.current = "home"
"""


class LoginScreen(Screen):
    def do_login(self):
        email, password = self.ids.email.text.strip(), self.ids.password.text
        if not email or not password:
            self.ids.status.text = "Remplis les deux champs."
            return
        try:
            data = fb.login(email, password)
            App.get_running_app().set_session(data)
            self.ids.status.text = ""
            self.manager.current = "home"
            self.manager.get_screen("home").load_products()
        except Exception as e:
            self.ids.status.text = str(e)


class RegisterScreen(Screen):
    def do_register(self):
        name = self.ids.name.text.strip()
        email = self.ids.email.text.strip()
        password = self.ids.password.text
        if not name or not email or not password:
            self.ids.status.text = "Remplis tous les champs."
            return
        if len(password) < 6:
            self.ids.status.text = "Le mot de passe doit avoir au moins 6 caractères."
            return
        try:
            data = fb.register(email, password)
            app = App.get_running_app()
            app.set_session(data)
            fb.save_profile(app.token, app.uid, email, name)
            self.manager.current = "home"
            self.manager.get_screen("home").load_products()
        except Exception as e:
            self.ids.status.text = str(e)


class HomeScreen(Screen):
    def on_enter(self):
        if App.get_running_app().token:
            self.load_products()

    def load_products(self):
        try:
            app = App.get_running_app()
            app.products = fb.list_products(app.token)
            self.show_products()
        except Exception as e:
            self.ids.products.clear_widgets()
            self.ids.products.add_widget(Label(text=f"Impossible de charger les annonces : {e}",
                                                size_hint_y=None, height=dp(70)))

    def show_products(self):
        if "products" not in self.ids:
            return
        box = self.ids.products
        box.clear_widgets()
        q = self.ids.search.text.strip().lower()
        cat = self.ids.category.text
        shown = 0
        for p in App.get_running_app().products:
            if q and q not in (str(p.get("title", "")) + " " + str(p.get("description", ""))).lower():
                continue
            if cat != "Toutes les catégories" and p.get("category") != cat:
                continue
            shown += 1
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(132),
                             padding=dp(8), spacing=dp(3))
            if p.get("imageUrl"):
                card.add_widget(AsyncImage(source=p["imageUrl"], size_hint_y=None,
                                           height=dp(105), allow_stretch=True))
            card.add_widget(Label(text=f"[b]{p.get('title','Produit')} — {p.get('price','')} USD[/b]",
                                  markup=True, halign="left", size_hint_y=None, height=dp(28)))
            card.add_widget(Label(text=f"{p.get('category','')} • Vendeur : {p.get('sellerName','')}",
                                  halign="left", size_hint_y=None, height=dp(25)))
            card.add_widget(Label(text=p.get("description", ""), halign="left"))
            if p.get("sellerUid") and p.get("sellerUid") != App.get_running_app().uid:
                contact = Button(text="Contacter ce vendeur", size_hint_y=None, height=dp(38))
                contact.bind(on_release=lambda _btn, item=p: self.contact_seller(item))
                card.add_widget(contact)
            if p.get("sellerUid") == App.get_running_app().uid:
                actions = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
                edit_btn = Button(text="Modifier")
                delete_btn = Button(text="Supprimer")
                edit_btn.bind(on_release=lambda _btn, item=p: self.edit_product(item))
                delete_btn.bind(on_release=lambda _btn, item=p: self.confirm_delete(item))
                actions.add_widget(edit_btn)
                actions.add_widget(delete_btn)
                card.add_widget(actions)
            box.add_widget(card)
        if not shown:
            box.add_widget(Label(text="Aucune annonce pour le moment.", size_hint_y=None, height=dp(65)))

    def contact_seller(self, product):
        app = App.get_running_app()
        receiver = product.get("sellerUid", "")
        if not receiver or receiver == app.uid:
            return
        screen = self.manager.get_screen("messages")
        screen.ids.receiver.text = receiver
        self.manager.current = "messages"
        screen.load_conversation()


class DirectoryScreen(Screen):
    sellers = []

    def on_pre_enter(self):
        self.load_sellers()

    def load_sellers(self):
        app = App.get_running_app()
        try:
            self.sellers = [u for u in fb.list_sellers(app.token) if u.get("uid") != app.uid]
            self.filter_sellers()
            self.ids.status.text = f"{len(self.sellers)} vendeur(s) trouvé(s)."
        except Exception as e:
            self.ids.status.text = str(e)
            self.ids.sellers.clear_widgets()

    def filter_sellers(self):
        if "sellers" not in self.ids: return
        q = self.ids.search.text.strip().lower()
        box = self.ids.sellers
        box.clear_widgets()
        found = 0
        for seller in self.sellers:
            name = str(seller.get("displayName", "Vendeur"))
            city = str(seller.get("city", ""))
            if q and q not in (name + " " + city).lower(): continue
            found += 1
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(100), padding=dp(7), spacing=dp(3))
            card.add_widget(Label(text=f"[b]{name}[/b]", markup=True, halign="left", size_hint_y=None, height=dp(30)))
            card.add_widget(Label(text=f"Ville : {city or 'Non renseignée'}", halign="left", size_hint_y=None, height=dp(25)))
            btn = Button(text="Envoyer un message", size_hint_y=None, height=dp(38))
            btn.bind(on_release=lambda _btn, uid=seller.get("uid", ""): self.open_chat(uid))
            card.add_widget(btn)
            box.add_widget(card)
        if not found:
            box.add_widget(Label(text="Aucun vendeur correspondant.", size_hint_y=None, height=dp(55)))

    def open_chat(self, uid):
        screen = self.manager.get_screen("messages")
        screen.ids.receiver.text = uid
        self.manager.current = "messages"
        screen.load_conversation()


class AddProductScreen(Screen):
    def publish(self):
        app = App.get_running_app()
        title = self.ids.title.text.strip()
        cat = self.ids.category.text
        price = self.ids.price.text.strip()
        desc = self.ids.description.text.strip()
        image_path = self.selected_image
        if not title or not price or not desc or cat == "Choisir une catégorie":
            self.ids.status.text = "Complète le nom, la catégorie, le prix et la description."
            return
        try:
            image_url = ""
            if image_path:
                if not os.path.isfile(image_path):
                    raise RuntimeError("Le chemin de la photo est introuvable.")
                image_url = fb.upload_product_image(app.token, image_path)
            product = {
                "title": title, "category": cat, "price": float(price),
                "description": desc, "sellerName": app.display_name or app.email,
                "sellerUid": app.uid, "imageUrl": image_url,
                "createdAt": datetime.utcnow().isoformat() + "Z"
            }
            fb.publish_product(app.token, product)
            self.ids.status.text = "Annonce publiée sur Firebase !"
            for key in ("title", "price", "description"):
                self.ids[key].text = ""
            self.selected_image = ""
            self.ids.photo_name.text = "Aucune photo"
            self.ids.preview.source = ""
            self.ids.category.text = "Choisir une catégorie"
            self.manager.current = "home"
            self.manager.get_screen("home").load_products()
        except Exception as e:
            self.ids.status.text = str(e)


class ProfileScreen(Screen):
    def on_pre_enter(self):
        app = App.get_running_app()
        try:
            profile = fb.get_profile(app.token, app.uid)
            app.display_name = profile.get("displayName") or app.display_name
            self.ids.display_name.text = app.display_name
            self.ids.phone.text = profile.get("phone", "")
            self.ids.city.text = profile.get("city", "Kinshasa")
            self.ids.profile_status.text = f"E-mail : {app.email}"
        except Exception as e:
            self.ids.profile_status.text = str(e)

    def save_profile(self):
        app = App.get_running_app()
        name = self.ids.display_name.text.strip()
        phone = self.ids.phone.text.strip()
        city = self.ids.city.text.strip() or "Kinshasa"
        if not name:
            self.ids.profile_status.text = "Entre un nom ou un nom de boutique."
            return
        try:
            fb.update_profile(app.token, app.uid, name, phone, city)
            app.display_name = name
            self.ids.profile_status.text = "Profil enregistré sur Firebase."
        except Exception as e:
            self.ids.profile_status.text = str(e)


class MessageScreen(Screen):
    def load_conversation(self):
        app = App.get_running_app()
        receiver = self.ids.receiver.text.strip()
        if not receiver:
            self.ids.status.text = "Entre d'abord l'UID de l'autre personne."
            return
        if receiver == app.uid:
            self.ids.status.text = "Tu ne peux pas ouvrir une conversation avec toi-même."
            return
        try:
            messages = fb.list_conversation(app.token, app.uid, receiver)
            box = self.ids.conversation
            box.clear_widgets()
            if not messages:
                box.add_widget(Label(text="Aucun message. Commence la conversation.",
                                     size_hint_y=None, height=dp(45)))
            for msg in messages:
                sender = "Moi" if msg.get("senderUid") == app.uid else "Autre personne"
                stamp = str(msg.get("createdAt", "")).replace("T", " ")[:16]
                label = Label(text=f"{sender} • {stamp}\\n{msg.get('message', '')}",
                              size_hint_y=None, height=dp(65), halign="left",
                              valign="middle")
                label.bind(size=lambda obj, value: setattr(obj, "text_size", value))
                box.add_widget(label)
            self.ids.status.text = f"{len(messages)} message(s) chargé(s)."
        except Exception as e:
            self.ids.status.text = str(e)

    def send(self):
        app = App.get_running_app()
        receiver = self.ids.receiver.text.strip()
        body = self.ids.body.text.strip()
        if not receiver or not body:
            self.ids.status.text = "Entre l'UID du destinataire et ton message."
            return
        if receiver == app.uid:
            self.ids.status.text = "Tu ne peux pas t'envoyer un message."
            return
        try:
            fb.send_message(app.token, app.uid, receiver, body)
            self.ids.body.text = ""
            self.ids.status.text = "Message envoyé."
            self.load_conversation()
        except Exception as e:
            self.ids.status.text = str(e)


class MarcheFacileApp(App):
    token = ""
    uid = ""
    email = ""
    display_name = ""
    products = ListProperty([])

    def build(self):
        self.title = "MARCHÉ FACILE"
        return Builder.load_string(KV)

    def set_session(self, data):
        self.token = data.get("idToken", "")
        self.uid = data.get("localId", "")
        self.email = data.get("email", "")
        self.display_name = self.email.split("@")[0] if self.email else "Utilisateur"

    def logout(self):
        self.token = self.uid = self.email = self.display_name = ""
        self.products = []
        self.root.current = "login"


if __name__ == "__main__":
    MarcheFacileApp().run()

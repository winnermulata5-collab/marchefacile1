import os
import requests
from urllib.parse import quote
from datetime import datetime, timezone
from firebase_config import API_KEY, PROJECT_ID, STORAGE_BUCKET

BASE = "https://identitytoolkit.googleapis.com/v1/accounts"
FS = f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}/databases/(default)/documents"
STORAGE = "https://firebasestorage.googleapis.com/v0/b"

def _key():
    if not API_KEY or API_KEY.startswith("REMPLACER"):
        raise RuntimeError("Configure API_KEY dans firebase_config.py.")
    return API_KEY

def _error(response):
    try: msg=response.json().get("error",{}).get("message","ERREUR_INCONNUE")
    except Exception: msg="ERREUR_RESEAU"
    translations={"EMAIL_EXISTS":"Cette adresse e-mail est déjà utilisée.","INVALID_EMAIL":"Adresse e-mail invalide.","WEAK_PASSWORD":"Mot de passe trop faible (6 caractères minimum).", "OPERATION_NOT_ALLOWED":"Active E-mail/Mot de passe dans Firebase Authentication.","INVALID_LOGIN_CREDENTIALS":"E-mail ou mot de passe incorrect.","EMAIL_NOT_FOUND":"Aucun compte avec cette adresse.","USER_DISABLED":"Ce compte est désactivé.","PERMISSION_DENIED":"Accès refusé. Vérifie les règles Firebase.","NOT_FOUND":"Ressource introuvable."}
    return RuntimeError(translations.get(msg,f"Firebase : {msg}"))

def auth_request(action,email,password):
    r=requests.post(f"{BASE}:{action}?key={_key()}",json={"email":email,"password":password,"returnSecureToken":True},timeout=25)
    if not r.ok: raise _error(r)
    return r.json()
def register(email,password): return auth_request("signUp",email,password)
def login(email,password): return auth_request("signInWithPassword",email,password)
def _headers(token): return {"Authorization":f"Bearer {token}","Content-Type":"application/json"}
def _encode(v):
    if isinstance(v,bool): return {"booleanValue":v}
    if isinstance(v,int): return {"integerValue":str(v)}
    if isinstance(v,float): return {"doubleValue":v}
    return {"stringValue":str(v)}
def _decode(v):
    for k in ("stringValue","integerValue","doubleValue","booleanValue","timestampValue"):
        if k in v:
            x=v[k]
            if k in ("integerValue","doubleValue"):
                try: return float(x) if k=="doubleValue" else int(x)
                except Exception: pass
            return x
    return ""
def _document(fields): return {"fields":{k:_encode(v) for k,v in fields.items()}}
def _fields(doc): return {k:_decode(v) for k,v in doc.get("fields",{}).items()}
def _request(method,url,**kw):
    r=requests.request(method,url,timeout=30,**kw)
    if not r.ok: raise _error(r)
    return r
def save_profile(token,uid,email,display_name):
    return update_profile(token,uid,display_name,"","Kinshasa")
def get_profile(token,uid):
    r=requests.get(f"{FS}/users/{quote(uid)}",headers=_headers(token),timeout=25)
    if r.status_code==404: return {}
    if not r.ok: raise _error(r)
    return _fields(r.json())
def update_profile(token,uid,display_name,phone="",city="Kinshasa"):
    payload={"uid":uid,"displayName":display_name,"phone":phone,"city":city}
    r=_request("PATCH",f"{FS}/users/{quote(uid)}",headers=_headers(token),json=_document(payload))
    return r.json()
def list_sellers(token):
    r=_request("GET",f"{FS}/users",headers=_headers(token))
    sellers=[]
    for doc in r.json().get("documents",[]):
        u=_fields(doc); u["uid"]=u.get("uid") or doc.get("name","").split("/")[-1]
        if u.get("uid"): sellers.append(u)
    return sellers
def publish_product(token,product):
    return _request("POST",f"{FS}/products",headers=_headers(token),json=_document(product)).json()
def list_products(token):
    r=_request("GET",f"{FS}/products",headers=_headers(token)); result=[]
    for doc in r.json().get("documents",[]):
        item=_fields(doc); item["document_name"]=doc.get("name",""); result.append(item)
    return sorted(result,key=lambda x:str(x.get("createdAt","")),reverse=True)
def upload_product_image(token,file_path):
    if not STORAGE_BUCKET or STORAGE_BUCKET.startswith("REMPLACER"): raise RuntimeError("Configure STORAGE_BUCKET pour activer les photos.")
    if not os.path.isfile(file_path): raise RuntimeError("Fichier photo introuvable.")
    name=quote("product_images/"+os.path.basename(file_path),safe="")
    url=f"{STORAGE}/{STORAGE_BUCKET}/o?uploadType=media&name={name}"
    with open(file_path,"rb") as f:
        r=requests.post(url,headers={"Authorization":f"Bearer {token}","Content-Type":"application/octet-stream"},data=f,timeout=60)
    if not r.ok: raise _error(r)
    return f"https://firebasestorage.googleapis.com/v0/b/{STORAGE_BUCKET}/o/{name}?alt=media"
def update_product(token,document_name,product):
    if not document_name: raise RuntimeError("Identifiant annonce absent.")
    params={"updateMask.fieldPaths":list(product.keys())}
    return _request("PATCH","https://firestore.googleapis.com/v1/"+document_name,headers=_headers(token),params=params,json=_document(product)).json()
def delete_product(token,document_name):
    if not document_name: raise RuntimeError("Identifiant annonce absent.")
    _request("DELETE","https://firestore.googleapis.com/v1/"+document_name,headers=_headers(token)); return True
def send_message(token,sender_uid,receiver_uid,message):
    if not message.strip(): raise RuntimeError("Le message est vide.")
    payload={"senderUid":sender_uid,"receiverUid":receiver_uid,"message":message.strip(),"createdAt":datetime.now(timezone.utc).isoformat()}
    return _request("POST",f"{FS}/messages",headers=_headers(token),json=_document(payload)).json()
def list_conversation(token,uid_a,uid_b):
    # Query filtrée côté serveur : ne télécharge pas toute la collection messages.
    def clause(field,who): return {"fieldFilter":{"field":{"fieldPath":field},"op":"EQUAL","value":{"stringValue":who}}}
    where={"compositeFilter":{"op":"OR","filters":[
        {"compositeFilter":{"op":"AND","filters":[clause("senderUid",uid_a),clause("receiverUid",uid_b)]}},
        {"compositeFilter":{"op":"AND","filters":[clause("senderUid",uid_b),clause("receiverUid",uid_a)]}}]}}
    body={"structuredQuery":{"from":[{"collectionId":"messages"}],"where":where,"orderBy":[{"field":{"fieldPath":"createdAt"},"direction":"ASCENDING"}]}}
    r=_request("POST",f"{FS}:runQuery",headers=_headers(token),json=body); msgs=[]
    for row in r.json():
        doc=row.get("document")
        if doc:
            m=_fields(doc); m["document_name"]=doc.get("name",""); msgs.append(m)
    return msgs

import json
from pathlib import Path
from datetime import datetime, timezone
from config.settings import settings, project_path

class Store:
    """MongoDB when available; durable local JSON fallback for easy local demos."""
    def __init__(self):
        self.client=None; self.db=None
        try:
            from pymongo import MongoClient
            client=MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=1200)
            client.admin.command('ping'); self.client=client; self.db=client[settings.mongodb_database]
        except Exception:
            self.client=None; self.db=None
        self.path=project_path('data/local_store.json'); self.path.parent.mkdir(parents=True,exist_ok=True)
        if not self.path.exists(): self.path.write_text(json.dumps({'users':[],'meals':[]},indent=2))
    @property
    def backend(self): return 'MongoDB' if self.db is not None else 'Local JSON fallback'
    def _read(self):
        try: return json.loads(self.path.read_text())
        except Exception: return {'users':[],'meals':[]}
    def _write(self,data): self.path.write_text(json.dumps(data,indent=2,default=str))
    def find_user(self,email):
        if self.db is not None: return self.db.users.find_one({'email':email})
        return next((x for x in self._read()['users'] if x['email']==email),None)
    def create_user(self,user):
        if self.db is not None: self.db.users.insert_one(user); return user
        d=self._read(); d['users'].append(user); self._write(d); return user
    def save_meal(self,meal):
        if self.db is not None: self.db.meals.insert_one(meal); return meal
        d=self._read(); d['meals'].append(meal); self._write(d); return meal
    def meals_for(self,email):
        if self.db is not None: return list(self.db.meals.find({'email':email},{'_id':0}).sort('created_at',-1))
        return sorted([x for x in self._read()['meals'] if x['email']==email],key=lambda x:x.get('created_at',''),reverse=True)
    def update_profile(self,email,profile):
        if self.db is not None: self.db.users.update_one({'email':email},{'$set':{'profile':profile}}); return
        d=self._read()
        for u in d['users']:
            if u['email']==email: u['profile']=profile
        self._write(d)
store=Store()

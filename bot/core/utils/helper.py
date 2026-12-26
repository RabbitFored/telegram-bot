import re
import dns.resolver
from pyrogram.enums import MessageEntityType
from datetime import timedelta

def strip_script_tags(page):
    pattern = re.compile(r'\s?on\w+="[^"]+"\s?')
    result = re.sub(pattern, "", page)
    pattern2 = re.compile(r'<script[\s\S]+?/script>')
    result = re.sub(pattern2, "", result)
    return result


def make_filter(userID):
  if isinstance(userID, str) and userID.startswith("@"):
    filter = {"username": userID[1:]}
  elif isinstance(userID, str) and userID.isdigit():
    filter = {'userid': int(userID)}
  else:
    filter = {'userid': userID}
  return filter

def get_user(message):
  userID = None
  args = message.text.split(" ")
  if len(args) > 1:
    userID = args[1]
    return userID
  elif message.reply_to_message:
    if message.reply_to_message.forward_from:
      userID = message.reply_to_message.forward_from.id
      return userID
  else:
    return None

def get_target_user(message, position=0):
  userID = None
  username = None

  args = (message.text or "").split(" ")
  entities = message.entities or []
  for entity in entities:
    if entity.type == MessageEntityType.MENTION:
      mention = message.text[entity.offset:entity.offset + entity.length]
      username = mention[1:] if mention.startswith("@") else mention
      return userID, username

  if entities and entities[0].type == MessageEntityType.BOT_COMMAND:
    command = args.pop(0) if args else None
  else:
    command = None

  if len(args) > position and args[position]:
    t = args[position]
    if t.isdigit():
      userID = int(t)
    else:
      username = t[1:] if t.startswith("@") else t
  elif command and message.reply_to_message:
    replied = message.reply_to_message
    if replied.forward_from:
      userID = replied.forward_from.id
    elif replied.from_user:
      userID = replied.from_user.id

  return userID, username

def generate_user(userinfo, userdata):
   from ..models import USER
   data = {
     "userid": userinfo['userid'],
     "username": userinfo['username'][-1] if userinfo.get('username') else "",
     "dc": userinfo.get('dc', 0),
     "name": userinfo['name'][-1] if userinfo.get('name') else "",
     "is_banned": bool(userinfo.get("is_banned",False))
     or bool(userdata.get("is_banned",False)),
     "warns": userdata.get("warns",0),
     "subscription": userdata.get("subscription", {"name": "free"}),
     "status": userdata.get("status","active"),
     "data": userdata.get("data", {}),
     "settings": userdata.get("settings",{}),
     "firstseen": userdata['firstseen'],
     "lastseen": userdata['lastseen']
   }
   if data["subscription"] == {}:
     data["subscription"]  = {"name": "free"}
   return USER(data)

def gen_user(data):
   from ..models import USER
   return USER(data)

def chunkstring(string, length):
  return (string[0+i:length+i] for i in range(0, len(string), length))

def parse_period(period: str):
   if not period or len(period) < 2:
      raise ValueError(f"Invalid period: {period!r}")
   unit = period[-1]
   value = int(period[:-1])

   if unit == 's':
     return timedelta(seconds=value)
   elif unit == 'd':
      return timedelta(days=value)
   elif unit == 'h':
      return timedelta(hours=value)
   elif unit == 'm':
       return timedelta(days=value * 30)  # Approximate a month as 30 days
   elif unit == 'y':
      return timedelta(days=value * 365)  # Approximate a year as 365 days
   else:
      raise ValueError(f"Invalid period unit: {unit}")
  
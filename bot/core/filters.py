from pyrogram import filters
from ..core.shared import CONFIG

#async def user_check(_, c, msg):
  
  #if msg.chat.type: TODO

#  userID = msg.from_user.id

  
  
  #allow self

    
  
  #allowed groups and subscribers
#  allowed_groups = CONFIG.settings["filters"]["exclude"].get("groups", [])
#  allowed_subscriptions = CONFIG.settings["filters"]["exclude"].get(
#      "subscriptions", [])
#
#  allowed_users = []
#  for group in allowed_groups:
#    allowed_users.extend(CONFIG.settings["groups"][group])
#
#  if userID in allowed_users:
#    return False
#
#  if user and user.subscription.get("name", "free") in allowed_subscriptions:
#    return False



class group(filters.Filter, set):
  def __init__(self, groups):
    if groups is None:
      self.groups = []
    elif isinstance(groups, list):
      self.groups = list(groups)
    else:
      self.groups = [groups]

  async def __call__(self, _, update):
    user = getattr(update, "from_user", None)
    if not user or not self.groups:
      return False
    return any(CONFIG.in_group(user.id, grp) for grp in self.groups)


#user_filter = filters.create(user_check)

def on_data(data):

  async def func(flt, _, query):
    return flt.data == query.data

  return filters.create(func, data=data)


def on_marker(data):

  async def func(flt, _, query):
    d = query.data.split("_")[0]
    return flt.data == d

  return filters.create(func, data=data)


def cmd(commands):
  prefixes = CONFIG.settings["commands"]["prefix"]
  case_sensitive = CONFIG.settings["commands"]["case_sensitive"]

  return filters.command(commands, prefixes, case_sensitive=case_sensitive)

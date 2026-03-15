from lxmfbot import LXMFBot

bot = LXMFBot("CastleBOT")

@bot.received
def echo_msg(msg):
    msg.reply(msg.content)

bot.run()

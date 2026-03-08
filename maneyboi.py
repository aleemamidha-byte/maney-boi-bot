import discord
from discord.ext import commands
import random
import json
import os

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="mb ", intents=intents)

currency = "Maney"
starting_money = 500

if not os.path.exists("money.json"):
    with open("money.json","w") as f:
        json.dump({},f)

def load_data():
    with open("money.json","r") as f:
        return json.load(f)

def save_data(data):
    with open("money.json","w") as f:
        json.dump(data,f)

def get_user(data,user):
    uid=str(user.id)
    if uid not in data:
        data[uid]={"money":starting_money}
    return data[uid]

@bot.event
async def on_ready():
    print("Maney Boi is online!")

@bot.command()
async def help(ctx):

    msg = """
**Maney Boi Casino Commands**

Money
mb balance
mb daily
mb leaderboard

Casino Games
mb coinflip <amount>
mb gamble <amount>
mb slots <amount>
mb blackjack <amount>
mb roulette <amount> <red/black/number>
mb wheel <amount>
mb scratch <amount>

Admin
mb givemaney @user <amount>
"""
    await ctx.send(msg)

@bot.command()
async def balance(ctx):

    data=load_data()
    user=get_user(data,ctx.author)

    await ctx.send(f"You have **{user['money']} {currency}**")

@bot.command()
async def daily(ctx):

    data=load_data()
    user=get_user(data,ctx.author)

    reward=random.randint(100,300)
    user["money"]+=reward

    save_data(data)

    await ctx.send(f"You got **{reward} {currency}**")

@bot.command()
async def coinflip(ctx,amount:int):

    data=load_data()
    user=get_user(data,ctx.author)

    if amount>user["money"]:
        await ctx.send("Not enough Maney.")
        return

    if random.choice([True,False]):
        user["money"]+=amount
        msg="You won!"
    else:
        user["money"]-=amount
        msg="You lost!"

    save_data(data)

    await ctx.send(msg)

@bot.command()
async def gamble(ctx,amount:int):

    data=load_data()
    user=get_user(data,ctx.author)

    if amount>user["money"]:
        await ctx.send("Not enough Maney.")
        return

    chance=random.randint(1,100)

    if chance>60:
        user["money"]+=amount
        msg="You won!"
    else:
        user["money"]-=amount
        msg="You lost!"

    save_data(data)

    await ctx.send(msg)

@bot.command()
async def slots(ctx,amount:int):

    data=load_data()
    user=get_user(data,ctx.author)

    if amount>user["money"]:
        await ctx.send("Not enough Maney.")
        return

    symbols=["🍒","🍋","💎","7️⃣"]
    spin=[random.choice(symbols) for _ in range(3)]

    if spin[0]==spin[1]==spin[2]:
        win=amount*3
        user["money"]+=win
        result=f"JACKPOT! You won {win} {currency}"
    else:
        user["money"]-=amount
        result=f"You lost {amount}"

    save_data(data)

    await ctx.send(" | ".join(spin)+"\n"+result)

@bot.command()
async def blackjack(ctx,amount:int):

    data=load_data()
    user=get_user(data,ctx.author)

    if amount>user["money"]:
        await ctx.send("Not enough Maney.")
        return

    player=random.randint(15,21)
    dealer=random.randint(15,21)

    if player>21:
        user["money"]-=amount
        msg="Bust! You lost."
    elif dealer>21 or player>dealer:
        user["money"]+=amount
        msg="You win!"
    elif player==dealer:
        msg="Tie."
    else:
        user["money"]-=amount
        msg="Dealer wins."

    save_data(data)

    await ctx.send(f"Your hand: {player}\nDealer: {dealer}\n{msg}")

@bot.command()
async def roulette(ctx,amount:int,bet):

    data=load_data()
    user=get_user(data,ctx.author)

    if amount>user["money"]:
        await ctx.send("Not enough Maney.")
        return

    number=random.randint(0,36)

    if bet=="red" and number%2==0:
        win=True
    elif bet=="black" and number%2==1:
        win=True
    elif bet.isdigit() and int(bet)==number:
        user["money"]+=amount*5
        win=True
    else:
        win=False

    if win:
        user["money"]+=amount
        msg="You won!"
    else:
        user["money"]-=amount
        msg="You lost."

    save_data(data)

    await ctx.send(f"Ball landed on {number}\n{msg}")

@bot.command()
async def wheel(ctx,amount:int):

    rewards=[0,50,100,200,500]

    data=load_data()
    user=get_user(data,ctx.author)

    spin=random.choice(rewards)

    if spin==0:
        user["money"]-=amount
        msg="You lost."
    else:
        user["money"]+=spin
        msg=f"You won {spin}!"

    save_data(data)

    await ctx.send(msg)

@bot.command()
async def scratch(ctx,amount:int):

    symbols=["💎","🍀","7️⃣","🍒"]
    draw=[random.choice(symbols) for _ in range(3)]

    data=load_data()
    user=get_user(data,ctx.author)

    if draw[0]==draw[1]==draw[2]:
        win=amount*4
        user["money"]+=win
        msg=f"JACKPOT! {win}"
    else:
        user["money"]-=amount
        msg="No match."

    save_data(data)

    await ctx.send(" | ".join(draw)+"\n"+msg)

@bot.command()
@commands.has_permissions(administrator=True)
async def givemaney(ctx,member:discord.Member,amount:int):

    data=load_data()
    user=get_user(data,member)

    user["money"]+=amount

    save_data(data)

    await ctx.send(f"Gave {amount} Maney to {member.name}")

@bot.command()
async def leaderboard(ctx):

    data=load_data()

    top=sorted(data.items(),key=lambda x:x[1]["money"],reverse=True)

    msg="**Maney Leaderboard**\n"

    for i,(uid,info) in enumerate(top[:10]):
        user=await bot.fetch_user(int(uid))
        msg+=f"{i+1}. {user.name} - {info['money']} Maney\n"

    await ctx.send(msg)

bot.run("YOUR_BOT_TOKEN")
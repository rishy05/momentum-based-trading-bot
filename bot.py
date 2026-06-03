import discord
from discord.ext import commands
import requests
import os
import json
from stock_logic import mean_reversion_strategy
from datetime import date
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)
from dotenv import load_dotenv
import os

load_dotenv()


bot_key = os.getenv("BOT_KEY")



initial_json_file_name = "companies.json"
parent_analysis_folder = "analysis_reports"

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} (ID: {bot.user.id})')
    print('------')
 
@bot.command()
async def ping(ctx):
    await ctx.channel.send(f"pong, {date.today()}")


@bot.command()
async def add(ctx):

    with open(initial_json_file_name, "r") as jj:
        existing_list = json.load(jj)
    print("Existing file: ", existing_list)
    needed_list = ctx.message.content.split(" ")

    company_list = needed_list[1: ]
    print("User list: ", company_list, "len of companu list: ", len(company_list))

    for i in company_list:
        if i in existing_list:
            print("Repeating: ", i)
            continue
        print("non repeating: ", i)
        existing_list.append(i)

    with open(initial_json_file_name, "w") as ww:
         json.dump(existing_list, ww)

    await ctx.channel.send(f"list sent by user: {company_list}, existing list: {existing_list}")
@bot.command()
async def remove(ctx):
    with open(initial_json_file_name, "r") as ff:
        exisitng_companies = json.load(ff)
    needed_list = ctx.message.content.split(" ")

    company_list = needed_list[1: ]

    for i in company_list:
        if i in exisitng_companies:
            exisitng_companies.remove(i)

    with open(initial_json_file_name, "w") as ww:
        json.dump(exisitng_companies, ww)

    await ctx.channel.send(f"Updated companies list: {exisitng_companies}")
    

@bot.command()
async def show(ctx):
    with open(initial_json_file_name, "r") as ff:
        exisitng_companies = json.load(ff)

    await ctx.channel.send(exisitng_companies)

@bot.command()
async def analyse(ctx):

    with open(initial_json_file_name, "r") as ff:
        exisitng_companies = json.load(ff)

    needed_list = ctx.message.content.split(" ")
    dum = [] 
    if len(needed_list) > 1:
        dum.append(needed_list[1])
        exisitng_companies = dum
        method = needed_list[2]
    

    for i in exisitng_companies:
        result = mean_reversion_strategy(i, stratergy=method)

        path_file = f"analysis_reports/return_stat_{i}.xlsx"
        image_file = f"analysis_images/return_stat_{i}.png"

        await ctx.channel.send(f"Result: {result}, \n\nSTRATEGY USED: {method}", files=[discord.File(path_file), discord.File(image_file)])

        os.remove(path_file)
        os.remove(image_file)



bot.run(bot_key)  # Replace with your bot's token

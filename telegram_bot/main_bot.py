import asyncio
import os
from dotenv import load_dotenv
from telegram import Update  , InlineKeyboardButton , InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder , CommandHandler , ContextTypes , MessageHandler , filters ,Application , CallbackQueryHandler
from  animie_api import search_name , trending_anime , chosing_randomly , anime_trivia_qizz
import random 


load_dotenv()

bot_token=os.environ.get("BOT_TOKEN")


current_question=0
score=0
questions = []

# Welcome message when user types /start
async def start(update: Update , context :ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(" welcome to telbot anime please chose a functionalty by typing /menu ")


# Display main menu with 4 options: search, trending, random, quiz
async def buttons(update:Update , context : ContextTypes.DEFAULT_TYPE):

    keyboard=[[InlineKeyboardButton("ANIME_SEARCHING",callback_data="1")],
               [InlineKeyboardButton("TOP_10_TRENDING",callback_data="2")],
               [InlineKeyboardButton("RANDOM",callback_data="3")],
               [InlineKeyboardButton("QUIZ_GAME",callback_data="4")]]
    markup=InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("please chose your query",reply_markup=markup)


# Handle menu button clicks - routes to search or trending submenu
async def response(update: Update , context : ContextTypes.DEFAULT_TYPE):

    query=update.callback_query # is the info of the callback event which button user clicked what message they clicked on and data from the button
    await query.answer()
    call_back_resp=query.data

    if call_back_resp == "1" :
        
        result = " please enter anime name here :"
        await query.edit_message_text(result)         


    elif call_back_resp == "2":
                

        keyboard=[[InlineKeyboardButton("TRENDING_ANIME",callback_data="ANIME")],
                  [InlineKeyboardButton("TRENDING_MANGA",callback_data="MANGA")]]
        markup=InlineKeyboardMarkup(keyboard)

        await query.edit_message_text("please chose the number of trending list :",reply_markup=markup)
        
# Search for anime by name and display info with cover image
async def retrive(update:Update ,context:ContextTypes.DEFAULT_TYPE):
    
    user_input= update.message.text   # this is what the user has typed 
    if user_input :

        anime_info = search_name(user_input)

    
        message_to_send =( f"title :{anime_info['title']}\n"
                      f" description :{anime_info['description']}\n"
                       f"episodes :{anime_info['episodes']}\n"
                        f"genres :{anime_info['genres']}\n"
                         f"popularity :{anime_info['popularity']}\n"
                          f"season :{anime_info['season']}\n "
                          f"aired:{anime_info['aired']}\n")
        await update.message.reply_photo(photo=anime_info["cover_image"],caption=message_to_send)
    


# Show top 10 trending anime or manga list
async def retrive_second(update:Update, context:ContextTypes.DEFAULT_TYPE):

    query=update.callback_query  # this is what user has chosen 
    await query.answer()


    trending_type= query.data       # this is the callback

    if trending_type == "ANIME" :

        list_of_trending=trending_anime(10,trending_type)

        for x in list_of_trending:
            title=x.get("title","NONE")
            description=x.get("description","NONE")
            episodes= x.get("episodes","NONE")
            genres=x.get("genres","NONE")
            averageScore=x.get("averageScore","NONE")
            cover=x.get("coverImage","NONE")

            message=f"title: {title}\n description: {description}\n episodes: {episodes}\n genres: {genres}\n avrage_score: {averageScore}"
            photo= await query.message.reply_photo(photo=cover)
            await query.message.reply_text(message) 

    
    else:  

        list_of_trending=trending_anime(10,trending_type)

        for x in list_of_trending:
            title=x.get("title","NONE")
            description=x.get("description","NONE")
            genres=x.get("genres","NONE")
            averageScore=x.get("averageScore","NONE")
            cover=x.get("coverImage","NONE")

            message=f"title: {title}\n description: {description}\n genres: {genres}\n average_score: {averageScore}"
            
            photo= await query.message.reply_photo(photo=cover)
            await query.message.reply_text(message)



# Display a random anime suggestion
async def anime_rand(update:Update , context:ContextTypes.DEFAULT_TYPE):
    query=update.callback_query
    await query.answer()

    callback_choise=query.data

    if callback_choise == "3" :
        data_dic=chosing_randomly()

        to_send=(f"english_title :{data_dic['english_title']}\n"
                 f"original_title : {data_dic['oringinal_title']}\n"
                 f"description :{data_dic['description']}\n"
                 f"episodes :{data_dic['episodes']}\n"
                 f"genres :{data_dic['genres']}\n"
                 f"coverImage :{data_dic['coverImage']}\n"
                )
        
        await query.message.reply_text(to_send)



# Display next quiz question with shuffled answer buttons
async def show_question(update,context):
    global current_question , questions

    the_dic_we_pull_from=questions[current_question]
    question_to_ask=the_dic_we_pull_from["question"]
    correct_answer=the_dic_we_pull_from["correct_answer"]
 
    if correct_answer == "True" or correct_answer == "False":
        incorrect_answer=the_dic_we_pull_from["incorrect_answers"]

        btns=[[InlineKeyboardButton(correct_answer,callback_data="TRUE")],
              [InlineKeyboardButton(incorrect_answer,callback_data="FALSE")]]
        random.shuffle(btns)
        
    else:
        first_incorrect=the_dic_we_pull_from["incorrect_answers"][0]
        second_incorrect=the_dic_we_pull_from["incorrect_answers"][1]
        third_incorrect=the_dic_we_pull_from["incorrect_answers"][2]

        btns=[[InlineKeyboardButton(correct_answer,callback_data="TRUE")],
               [InlineKeyboardButton(first_incorrect,callback_data="FALSE")],
               [InlineKeyboardButton(second_incorrect,callback_data="FALSE")],
               [InlineKeyboardButton(third_incorrect,callback_data="FALSE")]]
        random.shuffle(btns)
         
    await update.callback_query.edit_message_text(text=question_to_ask,reply_markup=InlineKeyboardMarkup(btns))


# Initialize quiz game and show first question
async def retrive_quiz(update:Update , context:ContextTypes.DEFAULT_TYPE):

    global  current_question , score , questions

    query=update.callback_query 
    await query.answer()

    the_call_back=query.data

    if the_call_back == "4":
        score=0 

         
        questions=anime_trivia_qizz()

        # print("the lenght of the qquestions is ",len(questions))  is 30 
        
        first_dic=questions[current_question]
        # print("dictionar we are acceessing",first_dic)
        question_to_show=f"question_{current_question} : {first_dic['question']}"  
        correct_answer =first_dic['correct_answer']
        # incorrect_answers_first=first_dic['incorrect_answers'][0]
        # incorrect_answers_second=first_dic['incorrect_answers'][1]
        # incorrect_answers_third=first_dic['incorrect_answers'][2]
         


        
        if correct_answer == "True" or correct_answer == "False":

                incorrect_answer=first_dic['incorrect_answers']
                buttons=[[InlineKeyboardButton(correct_answer,callback_data="TRUE")],
                    [InlineKeyboardButton(incorrect_answer,callback_data="FALSE")]]
                mark=InlineKeyboardMarkup(buttons)

                await query.edit_message_text(text=question_to_show,reply_markup=mark)
                random.shuffle(buttons)

        else :

            incorrect_answers_first=first_dic['incorrect_answers'][0]
            incorrect_answers_second=first_dic['incorrect_answers'][1]
            incorrect_answers_third=first_dic['incorrect_answers'][2]

            buttons=[[InlineKeyboardButton(correct_answer,callback_data="TRUE")],
                        [InlineKeyboardButton(incorrect_answers_first,callback_data="FALSE")],
                        [InlineKeyboardButton(incorrect_answers_second,callback_data="FALSE")],
                        [InlineKeyboardButton(incorrect_answers_third,callback_data="FALSE")]]
            random.shuffle(buttons)

            mark=InlineKeyboardMarkup(buttons)
            await query.edit_message_text(text=question_to_show,reply_markup=mark)


# Check answer, update score, move to next question or end quiz
async def checking_quiz(update:Update , context:ContextTypes.DEFAULT_TYPE):

    global questions , current_question , score 
    query=update.callback_query
    await query.answer()
    call_back_data=query.data

    current_answer=questions[current_question]["correct_answer"] # 

    if call_back_data == "TRUE": 
        score+=1
        await query.edit_message_text(text="CORRECT")
    else :
        await query.edit_message_text(text=f"FALSE  >>>>>{current_answer}<<<<< was the correct answer ")

    await asyncio.sleep(3)
    current_question+=1

    if current_question < len(questions) :
        await show_question(update,context)
    else :
        score=str(score)
        await query.message.reply_text(f"QUIZ DONE YOUR SCORE: {score}/10 :")


                                      
            

if __name__ == "__main__":

    app=ApplicationBuilder().token(bot_token).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("menu",buttons))
    app.add_handler(CallbackQueryHandler(response,pattern="^(1|2)$"))
    app.add_handler(MessageHandler(filters.TEXT & ~ filters.COMMAND,retrive))
    app.add_handler((CallbackQueryHandler(retrive_second,pattern="^(ANIME|MANGA)$")))
    app.add_handler(CallbackQueryHandler(anime_rand,pattern="^(3)$"))
    app.add_handler(CallbackQueryHandler(retrive_quiz,pattern="^(4)$"))
    app.add_handler(CallbackQueryHandler(checking_quiz,pattern="^(TRUE|FALSE)$"))


    app.run_polling()


     
    

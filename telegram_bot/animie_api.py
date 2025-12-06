import requests 
import json
import random
import html 
import time


def search_name(name):
    

    query=f"""query {{
    Media(search: "{name}" , type: ANIME) {{
    id
    title {{
      romaji
      english
    }}
    episodes
    description
    genres
    averageScore
    popularity
    season
    startDate{{year,month,day}}
    endDate{{year,month,day}}
    rankings{{id,rank,type}}
    coverImage{{color,extraLarge,large,medium}}
    }}
    }}
    """
    url="https://graphql.anilist.co"
    response = requests.post(url, json={'query': query})
    data = response.json()
    # print(json.dumps(data,indent=4))
    title=data["data"]["Media"]["title"]["english"]
    description=data["data"]["Media"]["description"]
    description_=description.replace("<br>"," ")
    description__=description_.replace("\n"," ") 
    short_description=description__[:200]+ "...".strip()
    episodes=data["data"]["Media"]["episodes"]
    genres_list=data["data"]["Media"]["genres"]
    genres=",".join(genres_list)
    averageScore=data["data"]["Media"]["averageScore"]
    popularity=data["data"]["Media"]["popularity"]
    season=data["data"]["Media"]["season"]
    start=data["data"]["Media"]["startDate"]
    end=data["data"]["Media"]["endDate"]
    start_date=f"{start['year']}/{start['month']}/{start['day']}"
    end_date=f"{end['year']}/{end['month']}/{end['day']}"
    aired=start_date+ "to"+end_date
    cover_image=data["data"]["Media"]["coverImage"]["large"]

    anime_data={"cover_image":cover_image,"title":title,
                       "description":short_description,
                       "episodes":episodes,
                       "genres":genres,
                       "averageScore":averageScore,
                       "popularity":popularity,
                       "season":season,
                       "aired":aired}
    return anime_data 

 

def trending_anime(number_per_page,type):
    
    query=f"""{{
  Page(perPage: {number_per_page}) {{
    media(type: {type}, sort: TRENDING_DESC) {{
      title {{
        romaji
        english
      }}
      description
      episodes
      genres
      averageScore
      coverImage {{
        large
      }}
    }}
  }}
}}"""
    trending_list=[]
    url="https://graphql.anilist.co"
    resp=requests.post(url,json={"query":query})
    data=resp.json()
    # print(json.dumps(data,indent=4))
    media_list=data["data"]["Page"]["media"]
    for x in media_list:
      title=x["title"].get("english") or "NONE"
      # print(title)

      description_tag=x.get("description").replace("</i>", " ").replace("\n"," ").replace("<br>" , " " ).replace("</b>"," ") or "NONE"
      description=description_tag
      episodes=x.get("episodes") or "NONE"
      genres_list=x.get("genres") or "NONE"
      genres=",".join(genres_list)
      averageScore=x.get("averageScore") or "NONE"
      coverImage=x.get("coverImage",{}).get("large") or "NONE"
      trending_dic={"title":title,
                    "description":description,
                    "episodes":episodes,
                    "genres":genres,
                    "averageScore":averageScore,
                    "coverImage":coverImage}
      trending_list.append(trending_dic)
    return trending_list

def chosing_randomly():
   
  random_page=random.randint(1,22000)
  query=f"""query MyQuery {{
  Page(page: {random_page},perPage: 1) {{
    pageInfo {{
      total
    }}
    media(type: ANIME) {{
      title {{
        english
         romaji
      }}
      description
      episodes
      genres
      coverImage {{
        large
      }}
      averageScore
    }}
    }}
    }}"""

  url="https://graphql.anilist.co"
  resp=requests.post(url,json={"query":query})
  data=resp.json()
  # print(json.dumps(data,indent=4))
  media=data["data"]["Page"]["media"]
  # print(media)
  for x in media :
    title_eng=x["title"].get("english") or "####"
    title_org=x["title"].get("romaji") or "####"
    description=x.get("description").replace("<i>"," ").replace("</i>"," ").replace("\n"," ").replace("<br>"," ").replace("</b>"," ") or "NONE"
    episodes=x.get("episodes") or "NONE"
    genres_lsit=x.get("genres") or "NONE"
    genres=",".join(genres_lsit)
    coverImage=x.get("coverImage",{}).get("large") or "NONE"
    # print(type(coverImage))
    averageScore=x.get("averageScore") or "*****"

    animie_random={"english_title":title_eng,
                   "oringinal_title":title_org,
                   "description":description,
                   "episodes":episodes,
                   "genres":genres,
                   "coverImage":coverImage,
                   "averageScore":averageScore}
  return animie_random
    

def anime_trivia_qizz():

  all_qestions=[]
   
  url="https://opentdb.com/api.php?amount=10&category=31"
  for x in range(3):
    try :
      response=requests.get(url)
      data=response.json()
      if "results"  in data and data["results"]:              
        results=data["results"]
    # print(json.dumps(results,indent=4))
        for x in results :
        # user_prompt=(input("chose: boolean/multiple:  >>"))

          answer_type=x.get("type") or "NONE"
        # answer_type=user_prompt
        # print(answer_type)
          if answer_type == "boolean":
            difficulty=html.unescape(x.get("difficulty") or "NONE")
            category=html.unescape(x.get("category") or "NONE")
            question=html.unescape(x.get("question") or "NONE")
            correct_answer=html.unescape(x.get("correct_answer"))
            incorrect_answers_list=[html.unescape(ans) for ans in x.get("incorrect_answers")]
            incorrect_answers="".join(incorrect_answers_ls)
        
            my_data_boolean = {"difficulty":difficulty,
                    "category":category,
                    "question":question,
                    "correct_answer":correct_answer,
                    "incorrect_answers":incorrect_answers}
            all_qestions.append(my_data_boolean)
        


          elif answer_type == "multiple" :

            difficulty=html.unescape(x.get("difficulty") or "NONE")
            category=html.unescape(x.get("category") or "NONE")
            question=html.unescape(x.get("question") or "NONE")
            correct_answer=html.unescape(x.get("correct_answer") or "NONE")
            incorrect_answers_ls=x.get("incorrect_answers") 
          

            my_data_multiple={"difficulty":difficulty,
                            "category":category,
                            "question":question,
                            "correct_answer":correct_answer,
                            "incorrect_answers":incorrect_answers_ls}
            all_qestions.append(my_data_multiple)

        return all_qestions 
      else:
        print(f"Attempt {x + 1}: No results in response")
    except  Exception as e :
      print("request failed reason was :",e)
    if x < 2 :
      print("Waiting 3 seconds")
      time.sleep(3)

  return[]
          
        

# ss=anime_trivia_qizz()
# print(json.dumps(ss,indent=4))      
   



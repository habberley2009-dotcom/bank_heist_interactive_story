# ================================================================
# INTERACTIVE STORY TEMPLATE
# ================================================================

#You can use this template to help set up your interactive story

# ------------------------------------------------
# SECTION 1 — IMPORTS AND PAGE SETUP
# ------------------------------------------------

#REMINDER:
#  Create an .env file and put your api key inside there
#    - GEMINI_API_KEY = "your key here"

# Create a .gitignore file
#  -write .env inside it 

import os
import random 
import streamlit as st
from dotenv import load_dotenv
from google import genai

if load_dotenv is not None:
    load_dotenv()


api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key and genai is not None else None

# ================================================================
# 1. PAGE SETUP 
# ================================================================

st.set_page_config(page_title="The bank heist", page_icon= "", layout="centered")
st.title("The Bank Heist")


# ------------------------------------------------
# SECTION 2 — GAME SETUP AND NAVIGATION

# ------------------------------------------------
if "game_started" not in st.session_state:
    st.session_state.game_started = False

    
def start_game(name):
    """Set the same starting values and seven-room route as the final app."""
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.health = 5
    st.session_state.max_health = 5
    st.session_state.inventory = ["lockpick"]
    st.session_state.rooms = ["outside_bank","reception","managers_office","vault","getaway" ]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False

def restart_game():
    st.session_state.clear()
    st.rerun()


def get_current_room():
    return st.session_state.rooms[st.session_state.room_number]


def continue_game():
    #Add 1 to your room_number variable
    #set your results and action_complete to false
    """Clear the last action and move to the next room."""
    st.session_state.room_number +=1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()


def set_result(result_type, message, value=""):
    """Save the outcome so it remains visible after a rerun."""
    st.session_state.result_type = result_type
    st.session_state.result_message = message
    st.session_state.result_value = value
    st.session_state.action_complete = True
    st.rerun()


# ------------------------------------------------
# SECTION 3 — PLAYER HELPERS

# ------------------------------------------------
def take_damage(amount):
    # [NEW] Like reducing the water in a bottle: never go below zero.
    st.session_state.health -= amount
    if st.session_state.health < 0:
        st.session_state.health = 0
 
 
def heal_player(amount):
    # [NEW] Like refilling the water bottle: never go above the limit.
    old_health = st.session_state.health
    st.session_state.health = min(
        st.session_state.max_health, st.session_state.health + amount
    )
    # RETURN how much the player actually recovered, not how much we offered.
    return st.session_state.health - old_health
 
 
def add_item(item):
    if item not in st.session_state.inventory:
        st.session_state.inventory.append(item)
 
 
def has_item(item):
    #checks if the item exists in the inventory
    return item in st.session_state.inventory
 
 
def remove_item(item):
    if item in st.session_state.inventory:
        st.session_state.inventory.remove(item)


# ------------------------------------------------
# SECTION 4 — GEMINI STORY FUNCTION
# ------------------------------------------------
def generate_story(room, action, outcome, fallback_message):
   #To help create the story you can pass in the room, action and outcome.
   #Remember you code the decision and Gemini is just helping to narrate it

    if client is None:
        return fallback_message

    inventory_text = ", ".join(st.session_state.inventory)
    prompt = f"""

you are the narrator to bank heist that is about to be attempted
Player: {st.session_state.player_name}
Room: {room}
Health / Energy: {st.session_state.health} / {st.session_state.max_health}
Inventory: {inventory_text}

Action:
{action}

Outcome:
{outcome}

Describe what happens in 30-50 words.



Do not change health or inventory.
Do not introduce new choices.
"""


    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "minimal"}
        )
        if interaction.output_text:
            return interaction.output_text
        return fallback_message
    except Exception as error:
        st.error(f"Gemini error: {error}")
        return fallback_message


# ------------------------------------------------
# SECTION 5 — GAME MECHANICS
#---------------------------------------------
def roll_dice(maxNumber =6):
    return random.randint(1,maxNumber)


# ------------------------------------------------
# SECTION 6 — DISPLAY FUNCTIONS

# ------------------------------------------------
def show_room(title, description):
    """Display a room heading and its description."""
    st.header(title)
    st.write(description)

def show_player_info():
    st.subheader(f"🧑 {st.session_state.player_name}")
    leftCol, rightCol = st.columns(2)
    with leftCol:
        st.write(f"❤️ Health: {st.session_state.health} / {st.session_state.max_health}")
    with rightCol:
        st.write(f"🎒 Inventory: {', '.join(st.session_state.inventory)}")
    st.caption(
        f"Room {st.session_state.room_number + 1}"
        f"of {len(st.session_state.rooms)}"
    )
    st.divider()    

def show_result():
    kind = st.session_state.result_type
    value = st.session_state.result_value

    if kind == "item":
        st.success(f"🎒 NEW ITEM: {value}")
    elif kind == "damage":
        st.error(f"💔 DAMAGE: You lose {value} health.")
    elif kind == "heal":
        st.success(f"💚 HEALED: You recover {value} health.")
    elif kind == "success":
        st.success("✅ Success!")
    else:
        st.info("The journey continues...")

    st.write(st.session_state.result_message)


def show_continue_button(text="Continue"):
    if st.button(text):
        continue_game()




# ================================================================
# 4. START SCREEN —
# ================================================================


if "game_started" not in st.session_state:
    st.session_state.game_started = False

if not st.session_state.game_started:

    st.write("You are on your way to a bank.")
    st.subheader("You are about to attempt a heist.")
    player_name = st.text_input("What is your name?")
    if st.button("the bank heist"):
        if player_name.strip():
            start_game(player_name.strip())
            st.rerun()
        else:
            st.warning("Enter your name before starting.")

# ------------------------------------------------
# SECTION 8 — MAIN GAME

# ------------------------------------------------

else:
     #The game will start/ carry on from here
    show_player_info()
    room = get_current_room()

    if st.session_state.health <= 0:
       #Game-over check: if health is zero, stop the game.
        if st.button("🔄 Try Again"):
            restart_game()
        st.stop()

# =====================================
# SCENE 1
# =====================================

    if room == "outside_bank":
            show_room("outside_bank", "you arrive outside a bank")
            if not st.session_state.action_complete:
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("enter the bank"):
                        # add_item("ITEM")
                        story = generate_story(
                            "outside_bank", "enter the bank",
                            "you enter the bank as it is during working hours",
                            "you enter the bank as it is during working hours."
                        )
                        set_result("success", story,)
                        st.rerun()
                
            else:
                show_result()
                show_continue_button()
# =====================================
# SCENE 2
# =====================================
   
    elif room == "reception":
            show_room("reception", "you enter the main reception of the bank")
            if not st.session_state.action_complete:
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("confront teller"):
                                add_item("money bundle1")
                                story = generate_story(
                                    "reception", "you confront the lady at the desk",
                                    "you enter the main reception of the bank and shout everyone to get on the floor this is a robbery, the teller hands you a money bundle",
                                    "everyone drops to the floor apart from the teller, the teller hands you a money bundle ."
                                )
                                set_result("item", story, "money bundle")
                                st.rerun()
                        with col2:
                             if st.button("go to the managers office"):
                                story = generate_story(
                                    "reception", "you go to the managers office and try the door",
                                    "the door is locked so you pick the lock with your lockpick",
                                    "you find the manager sat at his desk."
                                )
                                set_result("success", story)
                                st.rerun()
                             
            else:
                        show_result()
                        show_continue_button()
     
# =====================================
# SCENE 3
# =====================================

    elif room == "managers_office":
                     show_room("managers_office", "you enter the managers office")
                     if not st.session_state.action_complete:
                         col1, col2 = st.columns(2)
                         with col1:
                             if st.button("try to scare the manager"):
                                 roll = roll_dice()
                                 if roll >= 3:
                                    story = generate_story(
                                     "managers_office", "you successfully scare the manager",
                                     "the manager gives you the code to the vault 9876",
                                     "this will make getting in the vault easy."
                                 )
                                    set_result("success", story)
                                 else:
                                     story = generate_story(
                                                                          "managers_office", "you fail to scare the manager so gun butt him and demand the code",
                                                                          "the manager gives you the code to the vault 9876",
                                                                          "this will make getting in the vault easy."
                                                                      )
                                     set_result("success", story)  
                                       
                                 
                                 
                         with col2:
                                                        if st.button("threaten to shoot the manager"):
                                                            story = generate_story(
                                                                "managers office", "you pull out a gun",
                                                                "you tell the manager if he doesnt give you the vault code things wont end nice for him",
                                                                "he panicks and gives you the code 9876."
                                                            )
                                                            set_result("success", story)
                                                            st.rerun()
                     else:
                         show_result()
                         show_continue_button()
# =====================================
# SCENE 4
# =====================================
  
    elif room == "vault":
                              show_room("vault", "you enter the bank vault")
                              if not st.session_state.action_complete:
                                  col1, col2 = st.columns(2)
                                  vault_code = st.text_input("type code in here")
                                  with col1:
                                      if st.button("enter the code"):
                                        if vault_code:
                                          if vault_code=="9876":
                                               
                                        
                                            story = generate_story(
                                              "vault", "you enter the correct code",
                                              "the vault door swings open and the contents glisten before your eyes",
                                              "you grab what you can and make a run for it."
                                          )
                                            set_result("success", story,)
                                            st.rerun()
                                          else:
                                             st.warning("incorrect code try again")
                                        else:
                                             st.warning("please enter the code")
                                  
                              else:
                                  show_result()
                                  show_continue_button()
      
# =====================================
# SCENE 5
# =====================================
    elif room == "getaway":
         
                                       show_room("getaway", "you exit the bank through a back door but the police are coming down the road")
                                       if not st.session_state.action_complete:
                                           col1, col2 = st.columns(2)
                                           with col1:
                                               if st.button("make a run for your getaway car"):
                                                   # add_item("ITEM")
                                                   story = generate_story(
                                                       "getaway", "you make a break for your getaway car",
                                                       "you jump in your car and make your great escape",
                                                       "congratulations you got away with the loot and retreat to bali where you can live like a king for the rest of your life."
                                                   )
                                                   set_result("success", story,)
                                                   st.rerun()
                                                   with col2:
                                                                                if st.button("have a shootout with the police"):
                                                                                   story = generate_story(
                                                                                       "getaway", "you have a shootout with the police",
                                                                                       "you manage to takeout most of the officers but take damage in the process",
                                                                                       "you manage to limp to your getaway car injured but get away with the loot."
                                                                                       "congratulations you got away with the loot and retreat to bali where you can live like a king for the rest of your life."
                                                                                   )
                                                                                   set_result("success", story)
                                                                                   st.rerun()
       
    



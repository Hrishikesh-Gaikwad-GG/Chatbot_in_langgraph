import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage
import uuid



def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id


def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    # print('*'*35)
    # print(chatbot.get_state(config = {'configurable':{'thread_id': thread_id}}))
    return chatbot.get_state(config = {'configurable':{'thread_id': thread_id}}).values['messages']




if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread(st.session_state['thread_id'])




#sidebar UI

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New chat'):
    if len(st.session_state['message_history']) != 0:
        reset_chat()


st.sidebar.header('My Conversations')

for thread_id in reversed(st.session_state['chat_threads']):
    if st.sidebar.button(str(thread_id)) and st.session_state['thread_id'] != thread_id :
        if len(st.session_state['message_history']) == 0:
            st.session_state['chat_threads'].remove(st.session_state['thread_id'])
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        print('*'*25)
        print(messages)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'human'
                avatar = 'jethiya.jpg'

            else:
                role = 'assistant' 
                avatar = 'oggy.jpg'

            temp_messages.append({'role': role, 'content': msg.content, 'avatar': avatar})

        st.session_state['message_history'] = temp_messages



for message in st.session_state['message_history']:
    with st.chat_message(message['role'], avatar= message['avatar'], width = 'content'):
        st.text(message['content'])


user_input = st.chat_input('Type here...')



if user_input:

    st.session_state['message_history'].append({'role': 'human', 'content': user_input, 'avatar': 'jethiya.jpg'})
    with st.chat_message('human', avatar = 'jethiya.jpg', width = 'content'):
        st.write(user_input)


    CONFIG = {'configurable' : {'thread_id' : st.session_state['thread_id']}}

    generator_object = chatbot.stream(
            {'messages': [HumanMessage(content = user_input)]},
            config = CONFIG,
            stream_mode = 'messages'
            )
    



    with st.chat_message('assistant', avatar='oggy.jpg', width='content'):
        chatbot_output = st.write_stream(message_chunk.content for message_chunk, metadata in generator_object)

    st.session_state['message_history'].append({'role': 'assistant', 'content': chatbot_output, 'avatar': 'oggy.jpg'})
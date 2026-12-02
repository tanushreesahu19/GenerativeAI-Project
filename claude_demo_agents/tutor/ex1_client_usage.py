from dotenv import load_dotenv
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions, InMemorySessionStore, query
import asyncio
from helper import parse_message

MODEL_NAME = 'claude-haiku-4-5'

async def main():
    #session_storage = InMemorySessionStore()
    options = ClaudeAgentOptions(
        system_prompt="You are an helpful assistant",
        setting_sources=[],
        model=MODEL_NAME,
        max_turns=30,
        #session_id="2de346f4-995e-4350-91da-1ba042fdc2d7",
        resume="2de346f4-995e-4350-91da-1ba042fdc2d7",
        #session_store=session_storage
    )
    # async with ClaudeSDKClient(options=options) as client:
    #     # question = "My name is khaja and i live in hyderabad"
    #     # await client.query(question)
    #     # async for message in client.receive_messages():
    #     #     parse_message(message)

    #     question = "Where do i live?"

    #     await client.query(question)
    #     async for message in client.receive_messages():
    #         parse_message(message)
    question = "what is my name"
    async for message in query(prompt=question, options=options):
        parse_message(message)




if __name__ == "__main__":
    load_dotenv()
    asyncio.run(main())



import json
import uuid

import streamlit as st
from dotenv import find_dotenv, load_dotenv
from langchain_core.messages import HumanMessage
from langgraph.types import Command

# Load environment variables BEFORE importing graph
load_dotenv(find_dotenv(usecwd=True), override=True)

st.set_page_config(
    page_title="Real-World Multi-Agent Travel Planner",
    layout="wide"
)

# Import graph only after loading environment variables
from graph import app


# --------------------------------------------------
# HELPERS: PARSE MCP RESPONSES
# --------------------------------------------------

def parse_response(data):
    """Extract useful data from MCP responses and JSON strings."""

    if data is None:
        return None

    # Parse JSON strings
    if isinstance(data, str):
        text = data.strip()

        if not text:
            return None

        try:
            return parse_response(json.loads(text))
        except (json.JSONDecodeError, TypeError):
            return text

    # Handle MCP dictionaries
    if isinstance(data, dict):

        # MCP text content
        if data.get("type") == "text" and "text" in data:
            return parse_response(data["text"])

        return {
            key: parse_response(value)
            for key, value in data.items()
        }

    # Handle lists of MCP content blocks
    if isinstance(data, list):
        return [parse_response(item) for item in data]

    return data


def render_generic(title, data):
    """Render ordinary agent output."""

    st.subheader(title)

    parsed = parse_response(data)

    if parsed is None:
        st.info("No information available yet.")
    elif isinstance(parsed, str):
        st.markdown(parsed)
    else:
        st.write(parsed)


# --------------------------------------------------
# HOTEL RENDERER
# --------------------------------------------------

def render_hotels(data):

    st.subheader("🏨 Hotel Recommendations")

    parsed = parse_response(data)

    if not parsed:
        st.info("No hotel information available.")
        return

    # MCP responses may be a list containing one result
    if isinstance(parsed, list):
        for item in parsed:
            render_hotels(item)
        return

    if not isinstance(parsed, dict):
        st.write(parsed)
        return

    # Display a direct answer if provided
    answer = parsed.get("answer")

    if answer:
        st.markdown(answer)

    results = parsed.get("results", [])

    if not results and not answer:
        st.write(parsed)
        return

    for index, hotel in enumerate(results, start=1):

        if not isinstance(hotel, dict):
            st.write(hotel)
            continue

        title = hotel.get("title", f"Hotel result {index}")
        url = hotel.get("url", "")
        content = hotel.get("content", "")

        with st.expander(f"{index}. {title}", expanded=index == 1):

            if url:
                st.markdown(f"[Visit source]({url})")

            if content:
                st.markdown(content)


# --------------------------------------------------
# WEATHER RENDERER
# --------------------------------------------------

def render_weather(data):

    st.subheader("🌤️ Weather Information")

    parsed = parse_response(data)

    if not parsed:
        st.info("No weather information available.")
        return

    # Handle MCP list responses
    if isinstance(parsed, list):
        for item in parsed:
            render_weather(item)
        return

    if not isinstance(parsed, dict):
        st.write(parsed)
        return

    city = parsed.get("city", "Unknown location")
    temperature = parsed.get("temperature_c")
    feels_like = parsed.get("feels_like_c")
    humidity = parsed.get("humidity")
    condition = parsed.get("condition", "Not available")
    wind = parsed.get("wind_speed")

    st.markdown(f"### Weather in {city}")

    col1, col2, col3 = st.columns(3)

    with col1:
        if temperature is not None:
            st.metric("Temperature", f"{temperature} °C")

    with col2:
        if feels_like is not None:
            st.metric("Feels Like", f"{feels_like} °C")

    with col3:
        if humidity is not None:
            st.metric("Humidity", f"{humidity}%")

    st.write(f"**Condition:** {condition}")

    if wind is not None:
        st.write(f"**Wind Speed:** {wind} m/s")

    # Forecast
    forecast = parsed.get("forecast", [])

    if forecast:
        st.markdown("#### Weather Forecast")

        for item in forecast:

            if not isinstance(item, dict):
                continue

            datetime = item.get("datetime", "Unknown time")
            temp = item.get("temperature", "N/A")
            weather = item.get("weather", "N/A")

            st.write(
                f"**{datetime}** — {temp} °C, {weather}"
            )


# --------------------------------------------------
# SESSION MANAGEMENT
# --------------------------------------------------

st.title("🌍 Real-World Multi-Agent Travel Planner")

with st.sidebar:

    st.subheader("Session")

    user_id = st.text_input("User ID", value="demo_user")

    if "thread_id" not in st.session_state:
        st.session_state.thread_id = (
            f"{user_id}_{uuid.uuid4().hex[:8]}"
        )

    if st.button("New Thread"):

        st.session_state.thread_id = (
            f"{user_id}_{uuid.uuid4().hex[:8]}"
        )

        st.session_state.pop("waiting_for_approval", None)
        st.session_state.pop("latest_result", None)

        st.rerun()

    st.caption(f"Thread: {st.session_state.thread_id}")


# --------------------------------------------------
# USER INPUT
# --------------------------------------------------

query = st.text_area(
    "Travel request",
    placeholder=(
        "Plan a 7-day Japan trip under Rs. 2 lakh. "
        "I prefer budget hotels and no overnight flights."
    ),
    height=110,
)

config = {
    "configurable": {
        "thread_id": st.session_state.thread_id
    }
}


# --------------------------------------------------
# CREATE DRAFT PLAN
# --------------------------------------------------

if st.button("Create Draft Plan", type="primary"):

    if not query.strip():

        st.warning("Enter a travel request first.")

    else:

        with st.spinner("Your AI agents are planning the trip..."):

            result = app.invoke(
                {
                    "messages": [HumanMessage(content=query)],
                    "user_id": user_id,
                    "user_query": query,
                    "flight_results": "",
                    "hotel_results": "",
                    "weather_results": "",
                    "budget_results": "",
                    "itinerary": "",
                    "final_response": "",
                    "llm_calls": 0,
                },
                config=config,
            )

        st.session_state.latest_result = result

        st.session_state.waiting_for_approval = (
            "__interrupt__" in result
        )


# --------------------------------------------------
# DISPLAY AGENT RESULTS
# --------------------------------------------------

result = st.session_state.get("latest_result")

if result:

    st.divider()

    st.header("🧠 Supervisor Plan")

    st.write(
        result.get("supervisor_reasoning", "")
    )

    selected_agents = result.get("selected_agents", [])

    st.write("**Selected Agents:**")

    st.write(", ".join(selected_agents))

    st.divider()

    # Flight and Hotel
    col1, col2 = st.columns(2)

    with col1:

        render_generic(
            "✈️ Flight Planning",
            result.get("flight_results")
        )

    with col2:

        render_hotels(
            result.get("hotel_results")
        )

    st.divider()

    # Weather and Budget
    col3, col4 = st.columns(2)

    with col3:

        render_weather(
            result.get("weather_results")
        )

    with col4:

        render_generic(
            "💰 Budget Planning",
            result.get("budget_results")
        )

    st.divider()

    # Draft itinerary
    st.header("🗓️ Draft Itinerary")

    if "__interrupt__" in result:

        draft = result["__interrupt__"][0].value.get(
            "draft_itinerary", ""
        )

    else:

        draft = result.get("itinerary", "")

    if draft:
        st.markdown(draft)
    else:
        st.info("The itinerary has not been generated yet.")


# --------------------------------------------------
# HUMAN APPROVAL
# --------------------------------------------------

if st.session_state.get("waiting_for_approval"):

    st.divider()

    st.header("👤 Human Approval")

    approved = st.radio(
        "Approve this draft?",
        ["Yes", "No, revise it"],
        horizontal=True,
    )

    feedback = st.text_area(
        "Feedback",
        disabled=(approved == "Yes"),
    )

    if st.button("Submit Approval"):

        with st.spinner("Creating final travel plan..."):

            final_result = app.invoke(
                Command(
                    resume={
                        "approved": approved == "Yes",
                        "feedback": feedback,
                    }
                ),
                config=config,
            )

        st.session_state.latest_result = final_result
        st.session_state.waiting_for_approval = False

        st.rerun()


# --------------------------------------------------
# FINAL TRAVEL PLAN
# --------------------------------------------------

final_result = st.session_state.get("latest_result")

if final_result and final_result.get("final_response"):

    st.divider()

    st.header("🎉 Final Travel Plan")

    st.markdown(
        final_result["final_response"]
    )

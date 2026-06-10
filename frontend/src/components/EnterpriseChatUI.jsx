import React, {
  useRef
} from "react";

import ReactMarkdown from "react-markdown";

import api from "../api/axios";

export default function EnterpriseChatUI() {

  // ======================================================
  // USER STORAGE
  // ======================================================

  const initialUserName = (

    localStorage.getItem(
      "enterprise_user_name"
    ) || ""
  );

  // ======================================================
  // SESSION STORAGE
  // ======================================================

  const storedMessages = sessionStorage.getItem(
    "enterprise_chat_messages"
  );

  const storedSessionId = sessionStorage.getItem(
    "enterprise_session_id"
  );

  // ======================================================
  // STATES
  // ======================================================

  const [userName, setUserName] = React.useState(
    initialUserName
  );

  const [started, setStarted] = React.useState(
    Boolean(initialUserName)
  );

  const [sessionId, setSessionId] = React.useState(
    storedSessionId
  );

  const [loading, setLoading] = React.useState(false);

  const [messages, setMessages] = React.useState(

    storedMessages

      ? JSON.parse(storedMessages)

      : (

          initialUserName

            ? [

                {
                  sender: "bot",

                  text: `Welcome back ${initialUserName}, how may I help you today?`,

                  time: new Date().toLocaleTimeString([], {

                    hour: "2-digit",

                    minute: "2-digit",
                  }),
                },
              ]

            : []
        )
  );

  const [input, setInput] = React.useState("");

  const messagesEndRef = useRef(null);

  // ======================================================
  // CLEANUP SESSION
  // ======================================================

  React.useEffect(() => {

    const cleanupSession = async () => {

      if (!sessionId) return;

      try {

        await api.delete(

          `/session/${sessionId}`
        );

      } catch (error) {

        console.error(
          "Session cleanup failed:",
          error
        );
      }
    };

    window.addEventListener(
      "beforeunload",
      cleanupSession
    );

    return () => {

      window.removeEventListener(
        "beforeunload",
        cleanupSession
      );
    };

  }, [sessionId]);

  // ======================================================
  // AUTO SCROLL
  // ======================================================

  React.useEffect(() => {

    messagesEndRef.current?.scrollIntoView({

      behavior: "smooth"
    });

  }, [messages, loading]);

  // ======================================================
  // SAVE MESSAGES
  // ======================================================

  React.useEffect(() => {

    sessionStorage.setItem(

      "enterprise_chat_messages",

      JSON.stringify(messages)
    );

  }, [messages]);

  // ======================================================
  // SAVE SESSION ID
  // ======================================================

  React.useEffect(() => {

    if (sessionId) {

      sessionStorage.setItem(

        "enterprise_session_id",

        sessionId
      );
    }

  }, [sessionId]);

  // ======================================================
  // SEND MESSAGE
  // ======================================================

  const sendMessage = async () => {

    if (
      !input.trim()
      ||
      !started
    ) return;

    let currentSessionId = sessionId;

    // ==================================================
    // CREATE SESSION LAZILY
    // ==================================================

    if (!currentSessionId) {

      try {

        const response = await api.post(
          "/session/create"
        );

        currentSessionId = (
          response.data.session_id
        );

        setSessionId(
          currentSessionId
        );

      } catch (error) {

        console.error(
          "Session creation failed:",
          error
        );

        return;
      }
    }

    const userMessage = input;

    // ==================================================
    // ADD USER MESSAGE
    // ==================================================

    setMessages((prev) => [

      ...prev,

      {
        sender: "user",

        text: userMessage,

        time: new Date().toLocaleTimeString([], {

          hour: "2-digit",

          minute: "2-digit",
        }),
      },
    ]);

    setInput("");

    setLoading(true);

    try {

  // ==========================================
  // BUILD UPDATED CHAT HISTORY
  // ==========================================

  const updatedMessages = [

    ...messages,

    {
      sender: "user",

      text: userMessage,
    },
  ];

  // ==========================================
  // CALL STREAM API
  // ==========================================

  const response = await fetch(

    "http://127.0.0.1:8000/chat/stream",

    {

      method: "POST",

      headers: {

        "Content-Type":
        "application/json",
      },

      body: JSON.stringify({

        session_id:
        currentSessionId,

        message:
        userMessage,

        chat_history:
        updatedMessages
      }),
    }
  );

  // ==========================================
  // HANDLE INVALID RESPONSE
  // ==========================================

  if (!response.ok) {

    throw new Error(
      "Server error"
    );
  }

  // ==========================================
  // STREAM SETUP
  // ==========================================

  const reader = (
    response.body.getReader()
  );

  const decoder =
    new TextDecoder();

  let streamedText = "";

  // ==========================================
  // EMPTY BOT MESSAGE
  // ==========================================

  setMessages((prev) => [

    ...prev,

    {
      sender: "bot",

      text: "",

      time: new Date().toLocaleTimeString([], {

        hour: "2-digit",

        minute: "2-digit",
      }),
    },
  ]);

  // ==========================================
  // STREAM LOOP
  // ==========================================

  while (true) {

    const {

      done,

      value

    } = await reader.read();

    if (done) break;

    const chunk = decoder.decode(
      value
    );

    const cleanedChunk = chunk

      .replace(/data:/g, "")

      .replace(/\n\n/g, " ")

      .trim();

    streamedText += cleanedChunk;

    // ======================================
    // UPDATE LAST BOT MESSAGE
    // ======================================

    setMessages((prev) => {

      const updated = [...prev];

      updated[
        updated.length - 1
      ] = {

        ...updated[
          updated.length - 1
        ],

        text: streamedText
      };

      return updated;
    });
  }

} catch (error) {

  console.error(error);

  setMessages((prev) => [

    ...prev,

    {
      sender: "bot",

      text:
      "Unable to contact server.",

      time: new Date().toLocaleTimeString([], {

        hour: "2-digit",

        minute: "2-digit",
      }),
    },
  ]);

} finally {

  setLoading(false);
}
  };

  return (

    <div className="h-screen overflow-hidden bg-gradient-to-br from-purple-100 via-pink-50 to-white flex items-center justify-center p-6">

      <div className="w-full max-w-7xl h-[90vh] bg-white rounded-[40px] shadow-2xl overflow-hidden grid grid-cols-[320px_1fr]">

        {/* ======================================================
            LEFT PANEL
        ====================================================== */}

        <div className="bg-gradient-to-b from-violet-500 to-purple-600 text-white p-8 flex flex-col">

          <div>

            <div className="flex items-center gap-4 mb-12">

              <div className="w-14 h-14 rounded-2xl bg-white/20 flex items-center justify-center text-2xl font-bold">
                AI
              </div>

              <div>

                <h1 className="text-2xl font-bold">
                  RAG BOT
                </h1>

                <p className="text-purple-100 text-sm">
                  Smart Assistant
                </p>

              </div>

            </div>

            <div className="mt-20">

              <p className="text-purple-100 text-lg leading-8">
                Ask questions, retrieve knowledge,
                and interact naturally in real-time.
              </p>

            </div>

          </div>

        </div>

        {/* ======================================================
            CHAT SECTION
        ====================================================== */}

        <div className="flex flex-col bg-[#faf7ff] h-full overflow-hidden">

          {/* ======================================================
              HEADER
          ====================================================== */}

          <div className="h-24 bg-white border-b border-gray-100 flex items-center justify-between px-8">

            <div>

              <h2 className="text-2xl font-bold text-gray-800">
                RAG BOT
              </h2>

              <p className="text-green-500 text-sm mt-1">
                ● Online
              </p>

            </div>

          </div>

          {/* ======================================================
              CHAT BODY
          ====================================================== */}

          <div className="flex-1 overflow-y-auto p-8 space-y-6 min-h-0">

            {!started ? (

              <div className="h-full flex items-center justify-center">

                <div className="bg-white w-full max-w-xl rounded-[35px] shadow-xl p-10 text-center">

                  <div className="w-24 h-24 mx-auto rounded-3xl bg-gradient-to-r from-purple-500 to-violet-600 text-white flex items-center justify-center text-4xl font-bold mb-8 shadow-lg">
                    AI
                  </div>

                  <h2 className="text-5xl font-bold text-gray-800 mb-8">
                    Welcome
                  </h2>

                  <input
                    type="text"
                    placeholder="Enter your name"
                    value={userName}
                    onChange={(e) => setUserName(e.target.value)}
                    disabled={loading}
                    className="w-full rounded-2xl border border-gray-200 px-6 py-5 text-lg outline-none focus:ring-4 focus:ring-purple-200 mb-6"
                  />

                  <button
                    onClick={() => {

                      if (!userName.trim()) return;

                      localStorage.setItem(

                        "enterprise_user_name",

                        userName
                      );

                      setStarted(true);

                      setMessages([
                        {
                          sender: "bot",

                          text: `Hi ${userName}, how may I help you today?`,

                          time: new Date().toLocaleTimeString([], {

                            hour: "2-digit",

                            minute: "2-digit",
                          }),
                        },
                      ]);
                    }}
                    className="w-full bg-gradient-to-r from-purple-500 to-violet-600 text-white rounded-2xl py-5 text-lg font-semibold shadow-lg hover:scale-[1.02] transition-all"
                  >
                    Start Chat
                  </button>

                </div>

              </div>

            ) : (

              <>
                {messages.map((msg, idx) => (

                  <div
                    key={idx}
                    className={`flex ${
                      msg.sender === "user"
                        ? "justify-end"
                        : "justify-start"
                    }`}
                  >

                    <div
                      className={`max-w-[70%] px-6 py-5 rounded-[30px] shadow-md text-lg leading-8 whitespace-pre-wrap ${
                        msg.sender === "user"
                          ? "bg-gradient-to-r from-purple-500 to-violet-600 text-white rounded-br-md"
                          : "bg-white text-gray-800 rounded-bl-md"
                      }`}
                    >

                      <div>

                        <ReactMarkdown>
                          {msg.text}
                        </ReactMarkdown>

                        <div className={`

                          text-xs mt-3

                          ${msg.sender === "user"

                            ? "text-purple-100"

                            : "text-gray-400"
                          }
                        `}>

                          {msg.time}

                        </div>

                      </div>

                    </div>

                  </div>

                ))}

                {/* ==================================================
                    TYPING ANIMATION
                ================================================== */}

                {loading && (

                  <div className="flex justify-start">

                    <div className="bg-white px-6 py-5 rounded-[28px] shadow-md flex items-center gap-2">

                      <div className="w-3 h-3 bg-purple-400 rounded-full animate-bounce"></div>

                      <div className="w-3 h-3 bg-purple-400 rounded-full animate-bounce [animation-delay:0.2s]"></div>

                      <div className="w-3 h-3 bg-purple-400 rounded-full animate-bounce [animation-delay:0.4s]"></div>

                    </div>

                  </div>
                )}

                <div ref={messagesEndRef} />

              </>
            )}

          </div>

          {/* ======================================================
              INPUT SECTION
          ====================================================== */}

          <div className="p-6 bg-white border-t border-gray-100">

            <div className="flex items-center gap-4 bg-gray-50 rounded-3xl px-6 py-4 border border-gray-200">

              <input
                type="text"
                placeholder={

                  loading

                    ? "AI is responding..."

                    : "Type your message..."
                }
                value={input}
                disabled={loading}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {

                  if (e.key === "Enter") {

                    sendMessage();
                  }
                }}
                className="flex-1 bg-transparent outline-none text-lg"
              />

              <button
                onClick={sendMessage}
                disabled={loading}
                className={`

                  w-14 h-14 rounded-2xl

                  bg-gradient-to-r from-purple-500 to-violet-600

                  text-white text-xl font-bold shadow-lg

                  transition-all

                  ${loading

                    ? "opacity-50 cursor-not-allowed"

                    : "hover:scale-105"
                  }
                `}
              >
                ➤
              </button>

            </div>

          </div>

        </div>

      </div>

    </div>
  );
}
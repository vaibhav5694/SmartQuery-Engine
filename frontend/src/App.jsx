import { useState } from "react";
import axios from "axios";

function App() {
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState(null);

  const askQuestion = async () => {
    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/ask",
        {
          question,
        }
      );

      const taskId = res.data.id;

      setResponse({
        status: "PENDING",
      });

      const interval = setInterval(async () => {
        const taskRes = await axios.get(
          `http://127.0.0.1:8000/task/${taskId}`
        );

        setResponse(taskRes.data);

        if (
          taskRes.data.status === "SUCCESS" ||
          taskRes.data.status === "FAILED"
        ) {
          clearInterval(interval);
        }
      }, 2000);

    } catch (error) {
      console.error(error);
    }
  };

  return (
    <div style={{ padding: "30px" }}>
      <h1>NLP2SQL</h1>

      <input
        type="text"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask your question..."
        style={{
          width: "500px",
          padding: "10px",
        }}
      />

      <button
        onClick={askQuestion}
        style={{
          marginLeft: "10px",
          padding: "10px",
        }}
      >
        Ask
      </button>

      {response && (
        <div style={{ marginTop: "30px" }}>
          <h2>Status</h2>
          <p>{response.status}</p>

          {response.sql && (
            <>
              <h2>Generated SQL</h2>
              <pre>{response.sql}</pre>
            </>
          )}

          {response.result && (
            <>
              <h2>Result</h2>
              <pre>{response.result}</pre>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default App;
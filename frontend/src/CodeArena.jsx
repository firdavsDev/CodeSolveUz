import { useState } from "react";
import axios from "axios";
import Editor from "@monaco-editor/react";

export default function CodeArena() {
  const [language, setLanguage] = useState("python");
  const [code, setCode] = useState("print('Hello World')");
  const [inputData, setInputData] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setLoading(true);
    setResult(null);

    try {
      const res = await axios.post("http://localhost:8000/submit/", {
        language,
        code,
        input_data: inputData,
      });

      const submissionId = res.data.submission_id;
      // Poll result endpoint
      let status = "queued";
      while (status === "queued" || status === "running") {
        const r = await axios.get(
          `http://localhost:8000/result/${submissionId}`
        );
        status = r.data.status;
        if (status !== "queued" && status !== "running") {
          setResult(r.data);
        } else {
          await new Promise((resolve) => setTimeout(resolve, 1000)); // wait 1s
        }
      }
    } catch (err) {
      setResult({ status: "error", stderr: err.message });
    }

    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center p-4">
      <h1 className="text-2xl font-bold mb-4">🔥 Code Arena</h1>

      <div className="flex gap-4 mb-4">
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          className="border rounded p-2"
        >
          <option value="python">Python</option>
          <option value="cpp">C++</option>
          <option value="java">Java</option>
        </select>
        <input
          type="text"
          placeholder="Custom Input"
          value={inputData}
          onChange={(e) => setInputData(e.target.value)}
          className="border rounded p-2 w-64"
        />
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="bg-blue-600 text-white px-4 py-2 rounded disabled:opacity-50"
        >
          {loading ? "Running..." : "Run Code"}
        </button>
      </div>

      <div className="w-full max-w-3xl border rounded shadow">
        <Editor
          height="300px"
          defaultLanguage="python"
          language={language}
          theme="vs-dark"
          value={code}
          onChange={(value) => setCode(value)}
        />
      </div>

      {result && (
        <div className="mt-4 p-4 bg-white shadow rounded w-full max-w-3xl">
          <p className="font-bold">Status: {result.status}</p>
          {result.stdout && (
            <pre className="bg-gray-100 p-2 rounded mt-2">
              {result.stdout}
            </pre>
          )}
          {result.stderr && (
            <pre className="bg-red-100 p-2 rounded mt-2">
              {result.stderr}
            </pre>
          )}
        </div>
      )}
    </div>
  );
}

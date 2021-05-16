import React, { useState } from "react";
import axios from "axios";
import ProgressBar from "./progressBar";
import Download from "./Download";

const FileUpload = () => {
  // If you are using TypeScript the state will be
  // const [file, setFile] = useState<FileList | null>(null);
  const [file, setFile] = useState(null);
  const [progress, setProgress] = useState(0);

  const submitFile = async (e) => {
    e.preventDefault();
    try {
      if (!file) {
        throw new Error("Select a file first!");
      }
      const formData = new FormData();
      formData.append("file", file[0]);
      await axios.post(
        `https://abrutechtest.s3.amazonaws.com/uploads`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );
      // handle success
      console.log(formData);
    } catch (error) {
      // handle error
    }
  };

  return (
    <React.Fragment>
      <form className="m-3" onSubmit={submitFile}>
        <label className="form-label">Upload file</label>
        <br />
        <input type="file" onChange={(event) => setFile(event.target.files)} />
        <button className="btn-danger btn-sm" type="submit">
          Send
        </button>
      </form>
      <ProgressBar valueNow={progress} />
      <button
        className="btn-sm btn-danger"
        onClick={() => {
          console.log(file);
        }}
        onMouseMove={() =>
          setProgress(Math.min(100, parseFloat((progress + 0.5).toFixed(2))))
        }
      >
        +
      </button>
      <Download />
    </React.Fragment>
  );
};

export default FileUpload;

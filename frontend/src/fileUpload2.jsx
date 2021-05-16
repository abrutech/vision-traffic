import React, { useState } from "react";
import axios from "axios";
import ProgressBar from "./progressBar";
import Download from "./Download";
import * as tus from "tus-js-client";

const FileUpload2 = () => {
  // If you are using TypeScript the state will be
  // const [file, setFile] = useState<FileList | null>(null);
  const [files, setFiles] = useState(null);
  const [progress, setProgress] = useState(0);

  const submitFile = async (e) => {
    e.preventDefault();
    try {
      if (!files) {
        throw new Error("Select a file first!");
      }
      const file = files[0];

      // Create a new tus upload
      const upload = new tus.Upload(file, {
        // Endpoint is the upload creation URL from your tus server
        // endpoint: "http://localhost:1080/files/",
        // endpoint: "https://jsonplaceholder.typicode.com/posts",
        // endpoint: "https://abrutechtest.s3.amazonaws.com/uploads",
        endpoint:
          "http://abrutechtest.s3-website-ap-northeast-1.amazonaws.com/",
        // Retry delays will enable tus-js-client to automatically retry on errors
        retryDelays: [0, 3000], //, 5000, 10000, 20000],
        // Attach additional meta data about the file for the server
        metadata: {
          filename: file.name,
          filetype: file.type,
        },
        // Callback for errors which cannot be fixed using retries
        onError: function (error) {
          console.log("Failed because: " + error);
        },
        // Callback for reporting upload progress
        onProgress: function (bytesUploaded, bytesTotal) {
          var percentage = ((bytesUploaded / bytesTotal) * 100).toFixed(2);
          console.log(bytesUploaded, bytesTotal, percentage + "%");
          setProgress(percentage);
        },
        // Callback for once the upload is completed
        onSuccess: function () {
          console.log("Download %s from %s", upload.file.name, upload.url);
        },
      });

      upload.findPreviousUploads().then(function (previousUploads) {
        // Found previous uploads so we select the first one.
        if (previousUploads.length) {
          upload.resumeFromPreviousUpload(previousUploads[0]);
        }

        // Start the upload
        upload.start();
      });

      // handle success
    } catch (error) {
      // handle error
      console.log("Error caught");
    }
  };

  return (
    <React.Fragment>
      <form className="m-3" onSubmit={submitFile}>
        <label className="form-label">Upload file</label>
        <br />
        <input type="file" onChange={(event) => setFiles(event.target.files)} />
        <button className="btn-danger btn-sm" type="submit">
          Send
        </button>
      </form>
      <ProgressBar valueNow={progress} />
      <button
        className="btn-sm btn-danger"
        onClick={() => {
          console.log(files);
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

export default FileUpload2;

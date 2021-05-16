import React, { useState } from "react";
import axios from "axios";
import ProgressBar from "./progressBar";
import Download from "./Download";
import S3 from "react-aws-s3";

const ReactAwsS3 = () => {
  // If you are using TypeScript the state will be
  // const [file, setFile] = useState<FileList | null>(null);
  const [file, setFile] = useState(null);
  const [progress, setProgress] = useState(0);

  const submitFile = (e) => {
    e.preventDefault();

    const config = {
      bucketName: "abrutechtest",
      dirName: "uploads",
      region: "ap-northeast-1",
      accessKeyId: "AKIASJAAQWS2GQQNXQH6",
      secretAccessKey: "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",
      s3Url: "https://abrutechtest.s3.amazonaws.com/",
    };

    const ReactS3Client = new S3(config);
    /*  Notice that if you don't provide a dirName, the file will be automatically uploaded to the root of your bucket */
    const formData = new FormData();
    formData.append("file", file[0]);
    /* This is optional */
    const newFileName = "test-file";

    ReactS3Client.uploadFile(formData, newFileName)
      .then((data) => console.log(data))
      .catch((err) => console.error(err));

    /**
     * {
     *   Response: {
     *     bucket: "myBucket",
     *     key: "image/test-image.jpg",
     *     location: "https://myBucket.s3.amazonaws.com/media/test-file.jpg"
     *   }
     * }
     */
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

export default ReactAwsS3;

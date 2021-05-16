import React, { Component } from "react";
import S3FileUpload from "react-s3";

//Optional Import
import { uploadFile } from "react-s3";

const config = {
  bucketName: "abrutechtest",
  dirName: "uploads" /* optional */,
  region: "ap-northeast-1",
  accessKeyId: "AKIASJAAQWS2GQQNXQH6",
  secretAccessKey: "L32QqeQBRGvh5smiimFJXp2hFGD8FXlAJLBYsRFJ",
};

// /*  Notice that if you don't provide a dirName, the file will be automatically uploaded to the root of your bucket */

// S3FileUpload
//     .uploadFile(file, config)
//     .then(data => console.log(data))
//     .catch(err => console.error(err))

// //** OR *//

// uploadFile(file, config)
//     .then(data => console.log(data))
//     .catch(err => console.error(err))

class ReactS3Comp extends Component {
  constructor() {
    super();
  }

  upload(e) {
    S3FileUpload.uploadFile(e.target.files[0], config)
      .then((data) => console.log(data))
      .catch((err) => console.error(err));
  }

  render() {
    return (
      <div>
        <h1>React s3</h1>
        <input type="file" onChange={this.upload} />
      </div>
    );
  }
}

export default ReactS3Comp;

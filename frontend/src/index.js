import React from 'react';
import ReactDOM from 'react-dom';
import './index.css';
import reportWebVitals from './reportWebVitals';
import 'bootstrap/dist/css/bootstrap.css';
import '@uppy/core/dist/style.css'
import '@uppy/drag-drop/dist/style.css'
import FileUpload from './fileUpload';
import FileUpload2 from './fileUpload2';
import MyUploader from './RDUploder';
import ReactAwsS3 from './reactAwsS3';
// import S3UploadStream from './s3UploadStream';
import ReactS3Comp from './reactS3';
import UppyComp from './uppyComp';


ReactDOM.render(
  <React.StrictMode>
    {/* <App /> */}
    {/* <FileUpload/> */}
    {/* <FileUpload2/> */}
    {/* <MyUploader/> */}
    {/* <ReactAwsS3/> */}
{/* <S3UploadStream/> */}
{/* <ReactS3Comp/> */}
<UppyComp/>
  </React.StrictMode>,
  document.getElementById('root')
);

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
reportWebVitals();

import axios from "axios";

const isProd = true;
const LOCAL_BASE = "http://127.0.0.1:8000/api/v1";
const PROD_BASE =
  "https://cors-everywhere.herokuapp.com/http://vision-traffic.eba-gwvr3p8m.us-east-1.elasticbeanstalk.com/api/v1";
// const PROD_BASE = "https://abrutech.com/api/v1";

const BASE_ENDPOINT_URL = isProd ? `${PROD_BASE}` : `${LOCAL_BASE}`;
const ECHO_ENDPOINT = `${BASE_ENDPOINT_URL}/echo`;
const CLASSES_ENDPOINT = `${BASE_ENDPOINT_URL}/get_classes`;
const CREATE_SESSION_ENDPOINT = `${BASE_ENDPOINT_URL}/new_session`;
const VERIFY_SID_ENDPOINT = `${BASE_ENDPOINT_URL}/verify_sid`;
const SESSION_STATUS_ENDPOINT = `${BASE_ENDPOINT_URL}/get_session_status`;
const STREAM_STATUS_ENDPOINT = `${BASE_ENDPOINT_URL}/get_stream_status`;
const SET_SESSION_STATUS_UPLOADED_ENDPOINT = `${BASE_ENDPOINT_URL}/set_session_status_uploaded`;
const S3_FILE_PATHS_ENDPOINT = `${BASE_ENDPOINT_URL}/get_s3_file_paths`;
const S3_ROOT_FOLDER = "uploads";
const COPY_FROM_S3_ENDPOINT = `${BASE_ENDPOINT_URL}/copy_from_s3`;
const THUMBNAILS_ENDPOINT = `${BASE_ENDPOINT_URL}/get_thumbnail_paths`;
const STREAMS_CONFIG_ENDPOINT = `${BASE_ENDPOINT_URL}/set_streams_config`;
const GET_COUNTERS_ENDPOINT = `${BASE_ENDPOINT_URL}/get_counters_dict`;
const COUNTER_CONFIG_ENDPOINT = `${BASE_ENDPOINT_URL}/update_counters_config`;
const START_ALGORITHM_ENDPOINT = `${BASE_ENDPOINT_URL}/start`;
const SHEET_URL_ENDPOINT = `${BASE_ENDPOINT_URL}/get_sheet_url`;
const COUNTS_ENDPOINT = `${BASE_ENDPOINT_URL}/get_data_dict`;

export const UPPY_S3_UPLOAD_ENDPOINT = `${BASE_ENDPOINT_URL}/get_signed_upload_url`;
export const THUMBNAILS_BASE_URL =
  "https://abrutechtest.s3-ap-northeast-1.amazonaws.com";
export const BACK_STREAM_BASE_URL = `${BASE_ENDPOINT_URL}/get_tracking_frame`;
export const FEEDBACK_FORM_URL = "http://bit.ly/make-abrutech-better";
// export const STREAM_URL = `http://ec2-${PUBLIC_IP.replace(
//   /\./g,
//   "-"
// )}.ap-northeast-1.compute.amazonaws.com:${PORT}/api/v1/get_tracking_frame`;

export async function echoServer() {
  try {
    const response = await axios.post(ECHO_ENDPOINT, { data: "Echo back!" });
    console.log(response.data?.data);
  } catch (error) {
    console.log("error", error);
  }
}

export async function getClasses(sid, streamLabel) {
  try {
    const response = await axios.get(
      `${CLASSES_ENDPOINT}/${sid}/${streamLabel}`
    );
    console.log(response.data);
    return response.data; // might want to change as it can return a string
  } catch (error) {
    console.log(error);
  }
}

export async function getAllClasses() {
  try {
    const response = await axios.get(`${CLASSES_ENDPOINT}/all/all`);
    console.log(response.data);
    return response.data.classes; // might want to change as it can return a string
  } catch (error) {
    console.log(error);
  }
}

export async function createNewSession(email) {
  try {
    const response = await axios.post(CREATE_SESSION_ENDPOINT, email, {
      headers: {
        "content-type": "text",
      },
    });
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function verifySid(sid) {
  try {
    const response = await axios.post(`${VERIFY_SID_ENDPOINT}/${sid}`, {});
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function getSessionStatus(sid) {
  try {
    const response = await axios.get(`${SESSION_STATUS_ENDPOINT}/${sid}`);
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function getStreamStatus(sid, streamLabel) {
  try {
    const response = await axios.get(
      `${STREAM_STATUS_ENDPOINT}/${sid}/${streamLabel}`
    );
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}
export async function getValidStreamNames(sid) {
  try {
    const { data } = await axios.get(`${STREAM_STATUS_ENDPOINT}/${sid}/all`);
    console.log(data);
    const streamNames = typeof data === "object" ? Object.keys(data) : [];
    console.log(streamNames);
    return streamNames;
  } catch (error) {
    console.log(error);
  }
}

export async function setSessionStatusUploaded(sid) {
  try {
    const response = await axios.post(
      `${SET_SESSION_STATUS_UPLOADED_ENDPOINT}/${sid}`,
      {}
    );
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function getS3FilePaths(sid) {
  try {
    const { data } = await axios.get(`${S3_FILE_PATHS_ENDPOINT}/${sid}`);
    const s3FilePaths = data?.s3_paths || [];
    return s3FilePaths;
  } catch (error) {
    console.log(error);
  }
}

export function getFileNameFromPath(path) {
  // streamName === FileName.extension
  return path.split("/").pop();
}

export async function copyFromS3(sid, streamNames, s3Paths = false) {
  const load = {};
  streamNames.forEach((streamName) => {
    if (s3Paths) load[getFileNameFromPath(streamName)] = streamName;
    else load[streamName] = `${S3_ROOT_FOLDER}/${sid}/${streamName}`;
  });
  try {
    const response = await axios.post(`${COPY_FROM_S3_ENDPOINT}/${sid}`, load);
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function getThumbnails( // fix and check this
  sid,
  numberOfThumbnails,
  framesBetween,
  height = 384,
  width = 640
) {
  const config = {
    height,
    width,
    num_thumbnails: numberOfThumbnails,
    frames_between: framesBetween,
  };
  console.log(config);
  try {
    const response = await axios.get(`${THUMBNAILS_ENDPOINT}/${sid}`, {
      params: config,
    });
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function setStreamsConfig(sid, config) {
  //check
  console.log(config);
  try {
    const response = await axios.post(
      `${STREAMS_CONFIG_ENDPOINT}/${sid}`,
      config
    );
    console.log("send count config response: ", response.data);
    return response.data;
  } catch (error) {
    console.log("send count config failed. Error", error);
  }
}

export async function getAllStreamsConfig(sid) {
  try {
    const response = await axios.get(`${GET_COUNTERS_ENDPOINT}/${sid}/all`);
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function getStreamsConfig(sid, streamName) {
  try {
    const response = await axios.get(
      `${GET_COUNTERS_ENDPOINT}/${sid}/${streamName}`
    );
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log(error);
  }
}

export async function updateCountersConfig(sid, streamName, config) {
  //check
  console.log(config);
  try {
    const response = await axios.post(
      `${COUNTER_CONFIG_ENDPOINT}/${sid}/${streamName}`,
      config
    );
    console.log("update counter config response: ", response.data);
    return response.data;
  } catch (error) {
    console.log("update counter config failed. Error", error);
  }
}

export async function startAlgorithm(sid) {
  console.log(sid);
  try {
    const response = await axios.post(`${START_ALGORITHM_ENDPOINT}/${sid}`, {});
    console.log("start algorithm response: ", response.data);

    return response.data;
  } catch (error) {
    console.log("start algorithm failed. Error", error);
  }
}

export async function getAllSheetUrl(sid) {
  console.log(sid);
  try {
    const response = await axios.get(`${SHEET_URL_ENDPOINT}/${sid}/all`);
    console.log("getSheetUrl response: ", response.data);

    return response.data;
  } catch (error) {
    console.log("getSheetUrl failed. Error", error);
  }
}

export async function getSheetUrl(sid, streamName = "all") {
  console.log(sid, streamName);
  try {
    const response = await axios.get(
      `${SHEET_URL_ENDPOINT}/${sid}/${streamName}`
    );
    console.log("getSheetUrl response: ", response.data);

    return response.data;
  } catch (error) {
    console.log("getSheetUrl failed. Error", error);
  }
}

export async function getCounts(sid, streamName, requiredData = "period") {
  console.log("requesting :", requiredData);
  try {
    const response = await axios.get(
      `${COUNTS_ENDPOINT}/${sid}/${streamName}/${requiredData}`
    );
    console.log(response.data);
    return response.data;
  } catch (error) {
    console.log("getCount:: Failed.", error);
    throw new Error("Get count server error");
  }
}

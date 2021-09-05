import { setStreamsConfig, startAlgorithm } from "./apiCalls";
import fireLoadingModal from "./../utilities/fireLoadingModal";
import Swal from "sweetalert2";

export async function handleSubmit(sid, streams) {
  const config = {};

  Object.entries(streams).forEach(([streamName, stream]) => {
    config[streamName] = {
      interval_mins: stream.intervalMins,
      classes: filterActiveVehicleClasses(stream.activeVehicleClasses),
      counters: getCounterConfig(stream.counters),
    };
  });

  console.log("submitted config", config);
  fireLoadingModal({
    title: "Please wait!",
    text: "Starting the algorithm. This could take about a minute.",
  });

  const setConfigStatus = await setStreamsConfig(sid, config);
  let startAlgorithmStatus;
  if (setConfigStatus === "OK") {
    startAlgorithmStatus = await startAlgorithm(sid);
  } else {
    Swal.close();
    return "Failed";
  }
  Swal.close();
  return startAlgorithmStatus;
}

function filterActiveVehicleClasses(activeVehicleClasses) {
  const activeClasses = [];
  Object.entries(activeVehicleClasses).forEach(([vehicleClass, active]) => {
    active && activeClasses.push(vehicleClass);
  });
  return activeClasses;
}

function getCounterConfig(counters) {
  let formattedCounters = {};
  counters.forEach(
    (counter) =>
      (formattedCounters = { ...formattedCounters, ...counter.getJsonConfig() })
  );
  return formattedCounters;
}

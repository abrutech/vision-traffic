import React from "react";

import { Button, Card, Col, Row, Spinner } from "react-bootstrap";
import { css, StyleSheet } from "aphrodite";
import InputAdornment from "@material-ui/core/InputAdornment";
import Slider from "@material-ui/core/Slider";

import CheckBoxGroup from "./CheckBoxGroup";
import ControlFlowComponent from "./ControlFlowComponent";
import { Counter } from "./../tools/Counter";
import DrawArea from "./DrawArea";
import SelectCounterComponent from "./SelectCounterComponent";
import { THUMBNAILS_BASE_URL } from "../services/apiCalls";
import FormControl from "@material-ui/core/FormControl";
import FormHelperText from "@material-ui/core/FormHelperText";
import Input from "@material-ui/core/Input";

function CreateNewCounter(counterName) {
  if (!counterName) return;
  return new Counter(counterName);
}
function DeleteCounter(counter, counters) {
  if (!counter) return;
  const newCounters = counters.filter((c) => c !== counter);
  const selectedCounter = newCounters.length ? newCounters[0] : null;
  return {
    counters: newCounters,
    selectedCounter,
  };
}

const StreamConfigurationView = ({
  stream,
  setStream,
  // activeVehicleClasses,
  // setActiveVehicleClasses,
}) => {
  const {
    thumbnails,
    activeVehicleClasses,
    counters,
    selectedThumbnail,
    selectedCounter,
    intervalMins,
  } = stream;
  const numberOfThumbnails = thumbnails.length;
  const numberOfCounters = counters.length;
  const imageURL = `${THUMBNAILS_BASE_URL}/${
    thumbnails[selectedThumbnail - 1]
  }`;

  // useEffect(() => {
  //   console.log("StreamConfigurationView:", {
  //     stream,
  //     thumbnails,
  //     activeVehicleClasses,
  //   });
  // }, [stream]);

  const canvasWidth = (window.innerWidth * 3) / 5;
  const canvasHeight = (canvasWidth * 350) / 640;

  const changeDetected = false;
  return (
    <div>
      <Row>
        <Col sm={2}>
          <Card className="h-100">
            <Card.Header className="text-center">
              Counter Configuration
            </Card.Header>
            <Card.Body className="d-flex flex-column ">
              <div className="mb-3">
                <SelectCounterComponent
                  counters={counters}
                  selectedCounter={selectedCounter}
                  handleAddNewCounter={(name) => {
                    const newCounter = CreateNewCounter(name);
                    const counters = [...stream.counters, newCounter];
                    setStream({
                      ...stream,
                      counters,
                      selectedCounter: newCounter,
                    });
                  }}
                  handleChangeSelect={(counter) =>
                    setStream({ ...stream, selectedCounter: counter })
                  }
                />
                <p className="m-1 text-muted">
                  Number of Counters : {numberOfCounters}
                </p>
              </div>
              <ControlFlowComponent
                selectedCounter={selectedCounter}
                reRender={(counters) =>
                  setStream({ ...stream, counters: [...counters] })
                }
                counters={counters}
                onDeleteCounter={(counter) => {
                  const newCounters = DeleteCounter(counter, counters);
                  setStream({ ...stream, ...newCounters });
                }}
                handleLabelChange={(counter, newLabel) => {
                  counter.label = newLabel;
                  setStream({ ...stream });
                }}
              />
            </Card.Body>
            <Card.Footer className="d-flex justify-content-around">
              <Button
                className="px-1"
                disabled={!changeDetected}
                variant="success"
                size="sm"
              >
                Save Changes
              </Button>
              <Button
                className="px-1"
                disabled={!selectedCounter}
                variant="danger"
                size="sm"
              >
                Delete Counter
              </Button>
            </Card.Footer>
          </Card>
        </Col>
        <Col sm={8} className="px-0">
          {numberOfThumbnails ? (
            <Card className="h-100">
              <Card.Header className="text-center">Drawing Area</Card.Header>
              <Card.Body className="d-flex justify-content-center align-items-center">
                <div id="canvas-div" className="text-center">
                  <DrawArea
                    // canvasClassNames="w-100"
                    canvasRef="canvas"
                    imageURL={imageURL}
                    reRender={(counters) =>
                      setStream({ ...stream, counters: [...counters] })
                    }
                    counters={counters}
                    selectedCounter={selectedCounter}
                    // drawToolStatus={CANVAS_STAGES.DRAWING}
                    // width={640 * 1.37}
                    // height={350 * 1.37}
                    width={canvasWidth}
                    height={canvasHeight}
                    // width={drawAreaWidth}
                    // height={drawAreaHeight}
                  ></DrawArea>
                </div>
              </Card.Body>
              <Card.Footer>
                <Row>
                  <Col className="px-4" sm={8} lg={9} xl={10}>
                    <Slider
                      value={selectedThumbnail}
                      aria-labelledby="discrete-slider"
                      valueLabelDisplay="auto"
                      marks
                      step={1}
                      min={1}
                      max={numberOfThumbnails}
                      valueLabelFormat={(x) => `${x}/${numberOfThumbnails}`}
                      onChange={(e, newValue) => {
                        if (newValue !== selectedThumbnail) {
                          setStream({
                            ...stream,
                            selectedThumbnail: newValue,
                          });
                        }
                      }}
                    />
                    <FormHelperText>
                      Slide to change the background frames
                    </FormHelperText>
                  </Col>
                  <Col className="d-flex justify-content-cener">
                    <FormControl className={css(styles.interval)}>
                      <Input
                        id="interval"
                        value={intervalMins}
                        type="number"
                        disabled={!stream}
                        onChange={(e) => {
                          const newValue =
                            parseInt(e.target.value) > 0
                              ? parseInt(e.target.value)
                              : 1;
                          setStream({
                            ...stream,
                            intervalMins: newValue,
                          });
                        }}
                        endAdornment={
                          <InputAdornment position="end">
                            minutes
                          </InputAdornment>
                        }
                        aria-describedby="standard-weight-helper-text"
                      />
                      <FormHelperText id="standard-weight-helper-text">
                        Enter the time interval for stats
                      </FormHelperText>
                    </FormControl>
                  </Col>
                </Row>
              </Card.Footer>
            </Card>
          ) : (
            <Row className="h-100 justify-content-center align-items-center">
              <Spinner animation="border" />
            </Row>
          )}
        </Col>
        <Col>
          <CheckBoxGroup
            activeVehicleClasses={activeVehicleClasses}
            disableAll={false} //conditionally change this according to requirement
            onChange={(activeClasses) =>
              setStream({ ...stream, activeVehicleClasses: activeClasses })
            }
          />
        </Col>
      </Row>
    </div>
  );
};

const styles = StyleSheet.create({
  interval: {
    // maxWidth: 120,
  },
});

export default StreamConfigurationView;

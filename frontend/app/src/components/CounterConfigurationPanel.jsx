import React, { useEffect, useState } from "react";

import Button from "@material-ui/core/Button";
import Checkbox from "@material-ui/core/Checkbox";
import CheckBoxIcon from "@material-ui/icons/CheckBox";
import CheckBoxOutlineBlankIcon from "@material-ui/icons/CheckBoxOutlineBlank";
import FormControl from "@material-ui/core/FormControl";
import FormControlLabel from "@material-ui/core/FormControlLabel";
import FormHelperText from "@material-ui/core/FormHelperText";
import Input from "@material-ui/core/Input";
import InputAdornment from "@material-ui/core/InputAdornment";
import RemoveCircleOutlineIcon from "@material-ui/icons/RemoveCircleOutline";
import Step from "@material-ui/core/Step";
import StepButton from "@material-ui/core/StepButton";
import StepContent from "@material-ui/core/StepContent";
import Stepper from "@material-ui/core/Stepper";
import TextField from "@material-ui/core/TextField";
import Typography from "@material-ui/core/Typography";

import { LINE_TYPES_OBJECT } from "./../services/constants";

const stepLabel = {
  [LINE_TYPES_OBJECT.COUNT_LINE]: "Counting Line",
  [LINE_TYPES_OBJECT.EXIT_LINE]: "Turning Movements",
  [LINE_TYPES_OBJECT.SPEED_LINE]: "Speed Measurements",
};

const CounterConfigurationPanel = ({
  selectedCounter,
  reRender,
  counters,
  handleLabelChange,
}) => {
  const [activeStep, setActiveStep] = useState(-1);

  const { countLine, exitLine, speedLine } = selectedCounter || {};
  const noCounterSelected = !selectedCounter;
  const hasTurningMovement = !!selectedCounter?.hasTurningMovement;
  const measureSpeed = !!selectedCounter?.measureSpeed;

  const enabledStepsObject = {
    [LINE_TYPES_OBJECT.COUNT_LINE]: true,
    [LINE_TYPES_OBJECT.EXIT_LINE]: hasTurningMovement,
    [LINE_TYPES_OBJECT.SPEED_LINE]: measureSpeed,
  };

  const enabledStepsKeys = Object.keys(enabledStepsObject).filter(
    (k) => enabledStepsObject[k]
  );

  const completed = {
    [LINE_TYPES_OBJECT.COUNT_LINE]: !noCounterSelected && !!countLine,
    [LINE_TYPES_OBJECT.EXIT_LINE]:
      !noCounterSelected && hasTurningMovement && !!exitLine,
    [LINE_TYPES_OBJECT.SPEED_LINE]:
      !noCounterSelected && measureSpeed && !!speedLine,
  };
  const stepDisabled = {
    [LINE_TYPES_OBJECT.COUNT_LINE]: noCounterSelected,
    [LINE_TYPES_OBJECT.EXIT_LINE]: noCounterSelected || !hasTurningMovement,
    [LINE_TYPES_OBJECT.SPEED_LINE]: noCounterSelected || !measureSpeed,
  };

  const stepText = {
    [LINE_TYPES_OBJECT.COUNT_LINE]: completed[LINE_TYPES_OBJECT.COUNT_LINE]
      ? "Adjust the line or go to next step."
      : "Draw the counting line in the canvas.",
    [LINE_TYPES_OBJECT.EXIT_LINE]: completed[LINE_TYPES_OBJECT.EXIT_LINE]
      ? "Adjust the line or go to next step."
      : "Draw the exit line in the canvas.",
    [LINE_TYPES_OBJECT.SPEED_LINE]: completed[LINE_TYPES_OBJECT.SPEED_LINE]
      ? "Input the physical perpendicular distance from speed line to counting line."
      : "Draw the speed line in the canvas.",
  };

  const handleErase = (lineType) => {
    selectedCounter.deleteLine(lineType);
    reRender(counters);
  };

  useEffect(() => {
    setActiveStep(noCounterSelected ? -1 : 0);
  }, [noCounterSelected, setActiveStep, enabledStepsKeys.length]);

  return (
    <>
      <TextField
        required
        id="counter-name"
        label="Counter Name"
        disabled={noCounterSelected}
        value={selectedCounter?.label || ""}
        onChange={(e) => handleLabelChange(selectedCounter, e.target.value)}
      />
      <FormControlLabel
        control={
          <Checkbox
            disabled={noCounterSelected}
            icon={<CheckBoxOutlineBlankIcon fontSize="small" />}
            checkedIcon={<CheckBoxIcon fontSize="small" />}
            checked={hasTurningMovement}
            onChange={() => {
              selectedCounter.toggleTurningMovement();
              reRender(counters);
            }}
            name="turning"
          />
        }
        label="Turning movements?"
      />
      <FormControlLabel
        control={
          <Checkbox
            disabled={noCounterSelected}
            icon={<CheckBoxOutlineBlankIcon fontSize="small" />}
            checkedIcon={<CheckBoxIcon fontSize="small" />}
            checked={measureSpeed}
            onChange={() => {
              selectedCounter.toggleMeasureSpeed();
              reRender(counters);
            }}
            name="speed"
          />
        }
        label="Measure Speed?"
      />
      <hr />

      <Stepper
        className="px-0 py-1"
        nonLinear
        id="counter-config-stepper"
        activeStep={activeStep}
        orientation="vertical"
      >
        {enabledStepsKeys.map((stepKey, index) => (
          <Step
            key={stepKey}
            completed={completed[stepKey]}
            disabled={stepDisabled[stepKey]}
          >
            <StepButton onClick={() => setActiveStep(index)}>
              {stepLabel[stepKey]}
            </StepButton>
            <StepContent>
              <Typography>{stepText[stepKey]}</Typography>

              {stepKey === LINE_TYPES_OBJECT.SPEED_LINE && !!speedLine ? (
                <FormControl className="my-1">
                  <Input
                    id="perpendicular-distance-m"
                    type="number"
                    value={
                      selectedCounter?.speedLine?.realPerpendicularDistance ||
                      ""
                    }
                    onChange={(e) => {
                      const newValue =
                        parseInt(e.target.value) > 0
                          ? parseInt(e.target.value)
                          : 1;
                      selectedCounter.speedLine.setPerpendicularDistance(
                        newValue
                      );
                      reRender(counters);
                    }}
                    endAdornment={
                      <InputAdornment position="end">m</InputAdornment>
                    }
                    aria-describedby="perpendicular-distance"
                    inputProps={{
                      "aria-label": "distance",
                    }}
                  />
                  <FormHelperText id="perpendicular-distance">
                    Physical distance
                  </FormHelperText>
                </FormControl>
              ) : null}
              <Button
                variant="contained"
                color="secondary"
                size="small"
                disabled={!completed[stepKey]}
                startIcon={<RemoveCircleOutlineIcon />}
                onClick={() => handleErase(stepKey)}
              >
                Erase
              </Button>
            </StepContent>
          </Step>
        ))}
      </Stepper>
    </>
  );
};

export default CounterConfigurationPanel;

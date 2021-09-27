import React, { useEffect, useState } from "react";
import { LINE_TYPES_OBJECT } from "./../services/constants";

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

const steps = ["Counting line", "Turning Movements", "Speed Measurements"];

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

  const completed = [
    !noCounterSelected && !!countLine,
    !noCounterSelected && hasTurningMovement && !!exitLine,
    !noCounterSelected && measureSpeed && !!speedLine,
  ];
  const stepDisabled = [
    noCounterSelected,
    noCounterSelected || !hasTurningMovement,
    noCounterSelected || !measureSpeed,
  ];

  const stepText = [
    completed[0]
      ? "Adjust the line or go to next step."
      : "Draw the counting line in the canvas.",
    completed[1]
      ? "Adjust the line or go to next step."
      : "Draw the exit line in the canvas.",
    completed[2]
      ? "Input the physical perpendicular distance from speed line to counting line."
      : "Draw the speed line in the canvas.",
  ];

  const handleErase = (index) => {
    selectedCounter.deleteLine(Object.values(LINE_TYPES_OBJECT)[index]);
    reRender(counters);
  };

  useEffect(
    () => setActiveStep(noCounterSelected ? -1 : 0),
    [noCounterSelected, setActiveStep]
  );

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
        {steps.map((label, index) => (
          <Step
            key={label}
            completed={completed[index]}
            disabled={stepDisabled[index]}
          >
            <StepButton onClick={() => setActiveStep(index)}>
              {label}
            </StepButton>
            <StepContent>
              <Typography>{stepText[index]}</Typography>

              {index === 2 && !!speedLine ? (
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
                disabled={!completed[index]}
                startIcon={<RemoveCircleOutlineIcon />}
                onClick={() => handleErase(index)}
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

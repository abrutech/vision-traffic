import React from "react";

import CreatableSelect from "react-select/creatable";

function getOptionFromCounter(counter) {
  return { value: counter, label: counter.label };
}

function getSelectedOption(counters, isCounterSelected, selectedCounter) {
  const counter = counters.find((c) => c === selectedCounter);
  if (!isCounterSelected || !counter) return null;
  return getOptionFromCounter(counter);
}

const SelectCounterComponent = ({
  counters,
  selectedCounter,
  handleAddNewCounter,
  handleChangeSelect,
}) => {
  const isCounterSelected = !!selectedCounter;
  const selectedOption = getSelectedOption(
    counters,
    isCounterSelected,
    selectedCounter
  );
  const options = counters.map(getOptionFromCounter);

  return (
    <CreatableSelect
      isClearable
      autoFocus
      placeholder="Select/Create counter.."
      formatCreateLabel={(inputValue) => `Create new counter "${inputValue}"..`}
      createOptionPosition="first"
      noOptionsMessage={() => "Type a name to create a new counter"}
      value={selectedOption}
      onChange={(input, { action }) => {
        switch (action) {
          case "create-option": {
            handleAddNewCounter(input.label);
            break;
          }
          case "select-option": {
            handleChangeSelect(input.value);
            break;
          }
          case "clear": {
            handleChangeSelect(null);
            break;
          }

          default:
            break;
        }
      }}
      options={options}
    />
  );
};

export default SelectCounterComponent;

import React from "react";

import Autocomplete from "@material-ui/lab/Autocomplete";
import FormHelperText from "@material-ui/core/FormHelperText";
import TextField from "@material-ui/core/TextField";

const SelectCounterComponent = ({
  counters,
  selectedCounter,
  handleChangeSelect,
}) => {
  const numberOfCounters = counters.length;
  if (!numberOfCounters) return null;
  return (
    <div className="my-3">
      <Autocomplete
        options={counters}
        getOptionLabel={(option) => option.label}
        id="counter-selector"
        autoHighlight
        autoComplete
        blurOnSelect
        value={selectedCounter}
        onChange={(event, counter) => handleChangeSelect(counter)}
        renderInput={(params) => (
          <TextField {...params} label="Select a counter" variant="standard" />
        )}
      />
      <FormHelperText>{`Number of Counters : ${numberOfCounters}`}</FormHelperText>
    </div>
  );
};

export default SelectCounterComponent;

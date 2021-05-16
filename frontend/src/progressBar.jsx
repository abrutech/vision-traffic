import React from "react";

const ProgressBar = ({ valueNow }) => {
  return (
    <div className="progress w-50  m-3">
      <div
        className="progress-bar progress-bar-striped progress-bar-animated bg-success"
        role="progressbar"
        aria-valuenow={valueNow}
        aria-valuemin="0"
        aria-valuemax="100"
        style={{ width: `${valueNow}%` }}
      >
        {valueNow}%
      </div>
    </div>
  );
};

export default ProgressBar;

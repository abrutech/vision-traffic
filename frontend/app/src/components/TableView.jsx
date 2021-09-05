import React from "react";
import { Table } from "react-bootstrap";
import _ from "lodash";
import { titleCase } from "title-case";

const TableView = ({ data }) => {
  const { vehicleClasses, stats } = data;
  const counterNames = Object.keys(stats);
  if (_.isEmpty(dict)) return null;
  // const data = dict[streamName];
  // const counterLabels = Object.keys(data);

  return (
    <div className="d-flex m-4 text-center">
      <Table responsive striped bordered hover>
        <thead>
          <tr>
            <th>V Type\Counter</th>
            {counterNames.map((header, index) => (
              <th key={index}>{titleCase(header)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {vehicleClasses.map((label, vehicleLabelIndex) => (
            <tr key={vehicleLabelIndex}>
              <th>{label}</th>
              {counterNames.map((counter, index) => (
                <td key={index}>
                  {stats[counter].counts[vehicleLabelIndex] || 0}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <th>Total count</th>
            {counterNames.map((counterName, index) => (
              <td key={index}>
                {stats[counterName].counts.reduce(
                  (total, vCount) => total + vCount,
                  0
                )}
              </td>
            ))}
          </tr>
          <tr>
            <th>Avg speed (Kmph)</th>
            {counterNames.map((counterName, index) => (
              <td key={index}>
                {stats[counterName].avg_speed_kmph.toFixed(2)}
              </td>
            ))}
          </tr>
          <tr>
            <th>Avg time head (s)</th>
            {counterNames.map((counterName, index) => (
              <td key={index}>
                {stats[counterName].avg_time_headway_s.toFixed(2)}
              </td>
            ))}
          </tr>
          <tr>
            <th>Avg space lead (m)</th>
            {counterNames.map((counterName, index) => (
              <td key={index}>
                {stats[counterName].avg_space_headway_m.toFixed(2)}
              </td>
            ))}
          </tr>
        </tfoot>
      </Table>
    </div>
  );
};

export default TableView;

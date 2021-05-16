import React, { Component } from "react";

class Download extends Component {
  download() {
    // fake server request, getting the file url as response
    setTimeout(() => {
      const response = {
        file:
          "http://releases.ubuntu.com/12.04.5/ubuntu-12.04.5-alternate-amd64.iso",
      };
      // server sent the url to the file!
      // now, let's download:
      window.location.href = response.file;
      // you could also do:
      // window.open(response.file);
    }, 100);
  }
  render() {
    return <button onClick={this.download}>Download file </button>;
  }
}

export default Download;

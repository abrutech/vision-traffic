import Swal from "sweetalert2";

export default function fireLoadingModal(
  swalOptions,
  showLoadingAnimation = true
) {
  Swal.fire({
    title: "Loading!",
    text: `Wait a while`,
    allowOutsideClick: false,
    showConfirmButton: false,
    allowEscapeKey: false,
    allowEnterKey: false,
    ...swalOptions,
  });
  if (showLoadingAnimation) Swal.showLoading();
}

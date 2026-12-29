// One credited photograph can show different parts without re-encoding the image.
// Pixel rectangle in the original photograph, followed by its intrinsic size.
function framePartPhoto(image, box) {
  if (!Array.isArray(box) || box.length !== 6 || !box.every(Number.isFinite)) return;
  const [x, y, width, height, fullWidth, fullHeight] = box;
  if (x < 0 || y < 0 || width <= 0 || height <= 0 ||
      x + width > fullWidth || y + height > fullHeight) return;
  const frame = document.createElement("div");
  Object.assign(frame.style, {
    position: "relative", overflow: "hidden", marginInline: "auto",
    maxWidth: "100%", width: width + "px", aspectRatio: width + "/" + height
  });
  Object.assign(image.style, {
    position: "absolute", maxWidth: "none", width: (100 * fullWidth / width) + "%",
    height: "auto", left: (-100 * x / width) + "%", top: (-100 * y / height) + "%"
  });
  image.replaceWith(frame);
  frame.appendChild(image);
}

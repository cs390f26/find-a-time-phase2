

const form = document.getElementById("create-event-form");
const timeInputs = document.getElementById("time-inputs");
const addTimeButton = document.getElementById("add-time");
const formMessage = document.getElementById("form-message");


function addTimeInput(removable = true) {
  const currentInputs =
    document.querySelectorAll(".time-slot");

  if (currentInputs.length >= 10) {
    formMessage.textContent =
      "An event can have at most 10 times.";
    return;
  }

  const field = document.createElement("div");
  field.className = "field time-slot";

  const controls = document.createElement("div");
  controls.className = "time-controls";

  const dateInput = document.createElement("input");
  dateInput.type = "date";
  dateInput.className = "time-date";
  dateInput.setAttribute("aria-label", "Date");

  const hourInput = document.createElement("select");
  hourInput.className = "time-hour";
  hourInput.setAttribute("aria-label", "Start time");

  hourInput.add(new Option("Select time", ""));

  for (let hour = 0; hour < 24; hour++) {
    const period = hour < 12 ? "AM" : "PM";
    const displayHour = hour % 12 || 12;
    const value = String(hour).padStart(2, "0");

    hourInput.add(
      new Option(`${displayHour}:00 ${period}`, value)
    );
  }

  controls.append(dateInput, hourInput);
  field.append(controls);

  if (removable) {
    field.classList.add("field-with-action");

    const removeButton = document.createElement("button");
    removeButton.className = "btn btn-primary btn-icon";
    removeButton.type = "button";
    removeButton.textContent = "−";
    removeButton.setAttribute("aria-label", "Remove time");

    removeButton.addEventListener("click", () => {
      field.remove();
      formMessage.textContent = "";
    });

    field.append(removeButton);
  }

  timeInputs.append(field);
  formMessage.textContent = "";
}

async function createEvent(event) {
  event.preventDefault();

  formMessage.textContent = "";

  const eventName =
    document.getElementById("event-name").value;

  const creatorName =
    document.getElementById("creator-name").value;

  const inputs =
    document.querySelectorAll(".time-slot");

  const timeSlots = [];

for (const input of inputs) {
  const selectedDate =
    input.querySelector(".time-date").value;

  const selectedHour =
    input.querySelector(".time-hour").value;

  if (!selectedDate || selectedHour === "") {
    formMessage.textContent =
      "Please select a date and time for each slot.";
    return;
  }

  const date = new Date(
    `${selectedDate}T${selectedHour}:00:00`
  );

  timeSlots.push(date.toISOString());
}

const requestBody = {
  event_name: eventName,
  creator_name: creatorName,
  time_slots: timeSlots,
};

  try {
    const response = await fetch(API_BASE + "/events", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(requestBody),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.error?.message || "Could not create event."
      );
    }

    window.location.href =
      '/availability.html?id=' + encodeURIComponent(data.event_id);
  } catch (error) {
    formMessage.textContent = error.message;
    console.error(error);
  }
}


addTimeInput(false);
addTimeInput(false);

addTimeButton.addEventListener("click", () => {
  addTimeInput(true);
});

form.addEventListener("submit", createEvent);

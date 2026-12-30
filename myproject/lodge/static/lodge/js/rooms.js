
let selectedRoom = null;
let selectedRoomId = null;
let roomPrice = 0;
let facilityPrice = 0;

const roomButtons = document.querySelectorAll(".select-room");
const facilities = document.querySelectorAll(".facility");
const bookButton = document.getElementById("bookButton");


// Select Room

roomButtons.forEach(function(button) {

    button.addEventListener("click", function() {

        roomButtons.forEach(function(btn) {
            btn.classList.remove("selected");
            btn.textContent = "Select Room";
        });

        this.classList.add("selected");
        this.textContent = "Selected";

        selectedRoomId = this.dataset.id;
        selectedRoom = this.dataset.room;
        roomPrice = Number(this.dataset.price);

        document.getElementById("selectedRoom").textContent =
            selectedRoom;

        document.getElementById("roomPrice").textContent =
            "Rs. " + roomPrice;

        updateTotal();

        bookButton.disabled = false;

    });

});


// Select Facilities

facilities.forEach(function(facility) {

    facility.addEventListener("change", function() {

        facilityPrice = 0;

        facilities.forEach(function(item) {

            if (item.checked) {
                facilityPrice += Number(item.dataset.price);
            }

        });

        document.getElementById("facilityPrice").textContent =
            "Rs. " + facilityPrice;

        updateTotal();

    });

});


// Calculate Total

function updateTotal() {

    const total = roomPrice + facilityPrice;

    document.getElementById("totalPrice").textContent =
        "Rs. " + total;

}


// Book Now

bookButton.addEventListener("click", function() {

    if (!selectedRoomId) {

        alert("Please select a room first.");

        return;

    }

    const selectedFacilities = [];

    facilities.forEach(function(facility) {

        if (facility.checked) {

            selectedFacilities.push({
                name: facility.dataset.name,
                price: Number(facility.dataset.price)
            });

        }

    });

    const bookingData = {

        roomId: selectedRoomId,
        room: selectedRoom,
        roomPrice: roomPrice,
        facilities: selectedFacilities,
        facilityPrice: facilityPrice,
        total: roomPrice + facilityPrice

    };

    localStorage.setItem(
        "bookingData",
        JSON.stringify(bookingData)
    );

    // Send guests directly to the project's own login page.
    // After login, return them to the payment/booking page.
    if (bookButton.dataset.authenticated === "true") {
        window.location.href = bookButton.dataset.paymentUrl;
    } else {
        window.location.href = bookButton.dataset.loginUrl;
    }

});


// Room Search

const roomSearch = document.getElementById("roomSearch");
const searchButton = document.getElementById("searchButton");
const roomCards = document.querySelectorAll(".room-card");
const noSearchResults = document.getElementById("noSearchResults");


function searchRooms() {

    const searchValue = roomSearch.value.toLowerCase().trim();

    let found = false;

    roomCards.forEach(function(card) {

        const roomName = card.querySelector("h2").textContent.toLowerCase();

        if (roomName.includes(searchValue)) {

            card.style.display = "";
            found = true;

        } else {

            card.style.display = "none";

        }

    });

    noSearchResults.style.display = found ? "none" : "block";

}


searchButton.addEventListener("click", searchRooms);

roomSearch.addEventListener("input", searchRooms);

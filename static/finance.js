document.addEventListener("DOMContentLoaded", () => {
    const cash_button = document.querySelector('.add-funds');
    const modal_container = document.querySelector('.modal-container')


    //fetch data from server
    async function sendData(form) {
        try {
            let data = new FormData(form);
            let response = await fetch('/cash', {
                method: "POST",
                body: data,
            });

            return await response.json();

            } catch (e) {
                console.error(e)
            }
        }

    async function getDocHtml() {
        try {
            let document = await fetch("/static/test.html")
                                    .then(response => {
                                        return response.text();
                                    })
                                    .then(html => {
                                        const parser = new DOMParser();
                                        const doc = parser.parseFromString(html, "text/html")
                                        return doc;
                                    });
            return document;

            } catch(e) {
                console.error(e)
            }
        }

    //insert modal into page
    cash_button.addEventListener("click", async () => {

        let html_component = await getDocHtml();

        const modal = html_component.querySelector('.add-cash-modal');
        modal_container.appendChild(modal);
        setTimeout(()=> modal.classList.add('scaleup'), 10);

        const close_button = modal.querySelector(".close");

        close_button.addEventListener("click", () => modal_container.removeChild(modal));

        modal.addEventListener("click", (e)=> {
            if (e.target.matches('.add-cash-modal')) modal_container.removeChild(modal);
        });

        const form = modal.querySelector('.payment-form');
        const validate_section = modal.querySelector(".validate_message");

        //submit form
        form.addEventListener("submit", async(e)=>{
            e.preventDefault();

            let response =  await sendData(form);
            
            if (response.valid) {
                if (validate_section.matches('.wrong')) validate_section.classList.remove('wrong')

                validate_section.classList.add('correct');
                validate_section.innerText = "Your " + response.bank + " Transaction completed! $" + response.cash + " added to your wallet";

                const cash_ui = document.querySelectorAll('.update-cash');

                cash_ui.forEach((e)=> e.innerHTML = response.total.toFixed(2) + " <span>USD</span>");
                form.reset();
            } else {

                if (validate_section.matches('.correct')) validate_section.classList.remove('correct');

                validate_section.classList.add('wrong');
                validate_section.innerText = response.message;
                form.reset();
            }
        });
    });
});






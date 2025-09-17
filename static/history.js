document.addEventListener("DOMContentLoaded", ()=>{
    const purchase = document.querySelector(".purchase");
    const sale = document.querySelector(".sale");
    const all = document.querySelector(".all");
    const table_body = document.querySelector(".table-records");
    const pagination = document.querySelector(".pagination");

    let order = 'all';
    let state = 'all';
    let state_buble = "all";

    let table_number_index_start = 0;
    let table_number_index_end = 10;

    async function getRecords(query, start, end){
        let response = await fetch(`/records/${query}/${start}/${end}`);

        return await response.json();
    }

    async function recordsPages(query){
        let response = await fetch('/pages/' + query);
        return await response.json();
    }


    purchase.addEventListener("click", () => {
        table_number_index_start = 0;
        table_number_index_end = 10;
        handleButtons('purchase');
        pages('purchase');
        resetIcons();
    });

    sale.addEventListener("click", ()=> {
        table_number_index_start = 0;
        table_number_index_end = 10;
        handleButtons('sale');
        pages('sale');
        resetIcons();
    });

    all.addEventListener("click", ()=>{
        table_number_index_start = 0;
        table_number_index_end = 10;
        handleButtons('all');
        pages('all');
        resetIcons();
    });


    async function handleButtons(query) {
        let response = await getRecords(query, table_number_index_start, table_number_index_end);
        const fragment = document.createDocumentFragment();

        response.forEach((stock) => {
            let row = document.createElement('tr');
            row.innerHTML = `
                                <td>${stock.symbol}</td>
                                <td>${stock.price}$</td>
                                <td>${stock.company}</td>
                                <td>${stock.type}</td>
                                <td>${stock.amount}</td>
                                <td>${stock.total}$</td>
                                <td>${stock.date}</td>  `;

            fragment.appendChild(row);
        });

        table_body.innerHTML = '';
        table_body.appendChild(fragment);
        order = query;
    }

    async function handleSortButtons(query) {
        let response = await getRecords(query, table_number_index_start, table_number_index_end);
        const fragment = document.createDocumentFragment();

        if (state == 'all' || state == 'ascending') {

            //sort reponse in descending order.
            for (let i = 0; i < response.length - 1; i++) {
                let max_index = i;
                for (let j = i + 1; j < response.length; j++) {

                    if (response[j].price > response[max_index].price) {
                        max_index = j;
                    }

                    if (max_index != i) {
                        let temp = response[i];
                        response[i] = response[max_index];
                        response[max_index] = temp;
                    }
                }
            }
            state = 'descending';

        } else if (state == 'descending') {

            for (let i = 0; i < response.length - 1; i++) {

                let min_index = i;
                for (let j = i + 1; j < response.length; j++) {

                    if (response[j].price < response[min_index].price) {
                        min_index = j;
                    }

                    if (min_index != i) {
                        let temp = response[i];
                        response[i] = response[min_index];
                        response[min_index] = temp;

                    }
                }
            }
            state = 'ascending';
        }
        response.forEach((stock) => {
            let row = document.createElement('tr');
            row.innerHTML = `
                                <td>${stock.symbol}</td>
                                <td>${stock.price}$</td>
                                <td>${stock.company}</td>
                                <td>${stock.type}</td>
                                <td>${stock.amount}</td>
                                <td>${stock.total}$</td>
                                <td>${stock.date}</td>  `;

            fragment.appendChild(row);
        });

        table_body.innerHTML = '';
        table_body.appendChild(fragment);
    }


    async function handleSortButtonsWithBubble(query) {
        let response = await getRecords(query, table_number_index_start, table_number_index_end);
        const fragment = document.createDocumentFragment();

        if (state_buble == 'all' || state_buble == 'ascending') {

            let i, j, temp;
            let swapped;
            //sort reponse in descending order.
            for ( i = 0; i < response.length - 1; i++) {
                swapped = false;

                for (j = 0; j < response.length - i - 1; j++){
                    if (response[j].price <response[j + 1].price) {

                        temp = response[j];
                        response[j] = response[j + 1];
                        response[j + 1] = temp;
                        swapped = true;
                    }
                }

                if(swapped == false) break;

            }
            state_buble = 'descending';
        } else if (state_buble == 'descending') {

            let i, j, temp;
            let swapped;
            for ( i = 0; i < response.length - 1; i++) {
                 swapped = false;

                for (j = 0; j < response.length - i - 1; j++){
                    if (response[j].price > response[j + 1].price) {

                        temp = response[j];
                        response[j] = response[j + 1];
                        response[j + 1] = temp;
                        swapped = true;
                    }
                }

                if(swapped == false) break;

            }
            state_buble = 'ascending';
        }

        response.forEach((stock) => {
            let row = document.createElement('tr');
            row.innerHTML = `
                                <td>${stock.symbol}</td>
                                <td>${stock.price}$</td>
                                <td>${stock.company}</td>
                                <td>${stock.type}</td>
                                <td>${stock.amount}</td>
                                <td>${stock.total}$</td>
                                <td>${stock.date}</td>  `;

            fragment.appendChild(row);
        });

        table_body.innerHTML = '';
        table_body.appendChild(fragment);
    }

    const price_sort = document.querySelector('.sort-amount');
    const icon = document.querySelector('.sort-icon');

    price_sort.addEventListener('click', ()=> {

        if (icon.matches(".rotate")) {
            icon.classList.remove('rotate');
        } else {
            resetIcons();
            icon.classList.add("rotate");
        }

        handleSortButtons(order);

    })

    const total_sort = document.querySelector('.sort-total');
    const icon_total = document.querySelector('.sort-icon-total');

    total_sort.addEventListener('click', ()=> {

        if (icon_total.matches(".rotate")) {

            icon_total.classList.remove('rotate');
        } else {
            resetIcons();
            icon_total.classList.add("rotate");
        }

        handleSortButtonsWithBubble(order);
    });

    //PAGINATION

    //get index component
    async function getScroll(){
        try{
            let response = await fetch('/static/test.html')
                                .then(response => {
                                    return response.text();
                                })
                                .then(html => {
                                    const parser = new DOMParser();
                                    const doc = parser.parseFromString(html,'text/html');
                                    return doc;
                                })
            return response.querySelector('.page-scroll-container');
        } catch(e) {
            console.error(e);
        }

    }

    //display indexes in page
    async function pages(query) {
        let response = await recordsPages(query);

        if (response.pageable){
            let pages = response.pages;
            const content = await getScroll();
            const ul_list = content.querySelector('.index-list')
            const fragment = document.createDocumentFragment();

            pagination.innerHTML = '';
            for (let i = 0; i < pages; i++) {
                let li = document.createElement('li');
                let button_li = document.createElement('button');

                li.classList.add('index');
                button_li.setAttribute('value', i + 1);
                button_li.innerText = i + 1;

                li.appendChild(button_li);
                fragment.appendChild(li);
            }
            ul_list.appendChild(fragment);
            ul_list.firstElementChild.classList.add('selected');
            pagination.appendChild(content);
        } else {
            pagination.innerHTML = '';
        }
    }

    pagination.addEventListener('click', (event) => {

        const selected_button = pagination.querySelector('.index.selected button');
        const selected_button_container = pagination.querySelector('.index.selected');
        const buttons = pagination.querySelectorAll('.index button');
        let values = [];

        buttons.forEach((each) => {
            values.push(Number(each.value))
        });

        let max_element = Math.max(...values)
        let min_element = Math.min(...values)

        if (event.target.matches(".button_next-page")) {

            let index = selected_button.value * 10;

            if (table_number_index_end == index && max_element != selected_button.value) {

                table_number_index_start += 10;
                table_number_index_end += 10;

                selected_button_container.classList.remove("selected");

                const next_button = selected_button_container.nextElementSibling;
                if (next_button) {
                    next_button.classList.add("selected");
                }

                handleButtons(order);
            }
        }

        if (event.target.matches(".button_previous-page")) {

            let index = selected_button.value * 10;

            if (table_number_index_end == index && min_element != selected_button.value) {

                table_number_index_start -= 10;
                table_number_index_end -= 10;

                selected_button_container.classList.remove("selected");

                const previous_button = selected_button_container.previousElementSibling;
                if (previous_button) {
                    previous_button.classList.add("selected");
                }

                handleButtons(order);
            }
        }
    });

    pages(order);

    function resetIcons(){
        const sorting = document.querySelectorAll('.sorting');
            sorting.forEach((e) => {
                if (e.matches(".rotate")) {
                    e.classList.remove('rotate');
                }
            });
    }
});



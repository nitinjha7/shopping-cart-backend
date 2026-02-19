# Shopping Cart

My project focuses on building cart system backend using Django having functionalities  

- adding items to cart  
- Removing items from cart  
- Viewing cart info  
- Completing checkout and creating order  


## API routes implemented

### POST `/userId/addItem/`
Adds an item to the user’s cart and item details (itemId, quantity) are sent in the request body  

### POST `/userId/removeItem/`
Reduces item quantity by 1 and removes the item from the cart if quantity becomes zero  

### GET `/userId/viewCart/`
Returns current cart items with price, quantity, and total calculation  

### POST `/userId/checkout/`
Processes checkout using provided payment info, validates stock, create order, and clears the cart  


## Data models

**Item**  
→ `{id, name, price, description, and stock quantity}`  

**Cart**  
→ `{id, user}` → one cart per user.  

**CartItem**  
→ `{id, cart, item, quantity}`  

**Order**  
→ `{id, user, total_amount, status}`  

**OrderItem**  
→ `{id, order, item, quantity, purchase_price}`  


## Assumptions and constraints

- Each user has exactly one active cart.

- Items added to the cart do not reduce stock immediately and stock is only deducted during checkout because adding to a cart does not guarantee a purchase.  

- checkout runs inside a database transaction. Item rows are locked during checkout to prevent overselling when multiple users attempt to purchase the same item simultaneously.  

- i’ve used Django’s built in user model.

- excludes, payment gateway, shipping workflows and authentication layers.

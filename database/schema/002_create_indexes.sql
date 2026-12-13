-- Primary keys and UNIQUE constraints already supply their own indexes.
CREATE INDEX idx_orders_order_date ON public.orders(order_date); -- date ranges/monthly trends
CREATE INDEX idx_orders_customer_id ON public.orders(customer_id); -- customer joins/lifetime value
CREATE INDEX idx_customers_city ON public.customers(city); -- city filters
CREATE INDEX idx_customers_state ON public.customers(state); -- state filters
CREATE INDEX idx_products_category_id ON public.products(category_id); -- category filters/joins
CREATE INDEX idx_order_items_product_id ON public.order_items(product_id); -- product joins
-- UNIQUE(order_id, product_id) already supports order_id lookups: no duplicate index.

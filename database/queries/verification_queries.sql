-- name: total_customers
SELECT count(*) AS total_customers FROM public.customers;
-- name: total_orders
SELECT count(*) AS total_orders FROM public.orders;
-- name: total_revenue
SELECT coalesce(sum(total_amount - shipping_amount), 0) AS revenue_inr
FROM public.orders WHERE order_status = 'delivered';
-- name: top_10_products_by_revenue
SELECT p.product_id, p.product_name, sum(r.net_revenue) AS revenue_inr
FROM public.delivered_item_revenue r JOIN public.products p USING (product_id)
GROUP BY p.product_id, p.product_name ORDER BY revenue_inr DESC, p.product_id LIMIT 10;
-- name: revenue_by_city
SELECT c.city, sum(o.total_amount - o.shipping_amount) AS revenue_inr
FROM public.orders o JOIN public.customers c USING (customer_id) WHERE o.order_status = 'delivered'
GROUP BY c.city ORDER BY revenue_inr DESC, c.city;
-- name: revenue_by_state
SELECT c.state, sum(o.total_amount - o.shipping_amount) AS revenue_inr
FROM public.orders o JOIN public.customers c USING (customer_id) WHERE o.order_status = 'delivered'
GROUP BY c.state ORDER BY revenue_inr DESC, c.state;
-- name: monthly_revenue_trend
SELECT date_trunc('month', order_date)::date AS month, count(*) AS delivered_orders,
       sum(total_amount - shipping_amount) AS revenue_inr
FROM public.orders WHERE order_status = 'delivered'
GROUP BY month ORDER BY month;
-- name: revenue_by_category
SELECT c.category_id, c.category_name, sum(r.net_revenue) AS revenue_inr
FROM public.delivered_item_revenue r JOIN public.products p USING (product_id)
JOIN public.categories c USING (category_id)
GROUP BY c.category_id, c.category_name ORDER BY revenue_inr DESC, c.category_id;
-- name: average_order_value
SELECT round(avg(total_amount - shipping_amount), 2) AS delivered_merchandise_aov_inr
FROM public.orders WHERE order_status = 'delivered';
-- name: orders_by_status
SELECT order_status, count(*) AS orders FROM public.orders GROUP BY order_status ORDER BY orders DESC, order_status;
-- name: revenue_by_payment_method
SELECT payment_method, sum(total_amount - shipping_amount) AS revenue_inr
FROM public.orders WHERE order_status = 'delivered' GROUP BY payment_method ORDER BY revenue_inr DESC, payment_method;
-- name: top_customers_by_lifetime_value
SELECT c.customer_id, c.customer_name, count(*) AS delivered_orders,
       sum(o.total_amount - o.shipping_amount) AS lifetime_value_inr
FROM public.customers c JOIN public.orders o USING (customer_id) WHERE o.order_status = 'delivered'
GROUP BY c.customer_id, c.customer_name ORDER BY lifetime_value_inr DESC, c.customer_id LIMIT 10;
-- name: dataset_summary
SELECT (SELECT count(*) FROM public.categories) AS categories,
       (SELECT count(*) FROM public.products) AS products,
       (SELECT count(*) FROM public.customers) AS customers,
       (SELECT count(*) FROM public.orders) AS orders,
       (SELECT count(*) FROM public.order_items) AS order_items,
       (SELECT min(order_date) FROM public.orders) AS first_order,
       (SELECT max(order_date) FROM public.orders) AS last_order,
       (SELECT count(DISTINCT city) FROM public.customers) AS cities,
       (SELECT count(DISTINCT state) FROM public.customers) AS states;
-- name: segment_spending
SELECT c.customer_segment, count(*) AS delivered_orders,
       round(avg(o.total_amount - o.shipping_amount), 2) AS aov_inr
FROM public.orders o JOIN public.customers c USING (customer_id) WHERE o.order_status = 'delivered'
GROUP BY c.customer_segment ORDER BY aov_inr DESC;
-- name: category_year_trend
SELECT c.category_name, extract(year FROM r.order_date)::integer AS year, sum(r.net_revenue) AS revenue_inr
FROM public.delivered_item_revenue r JOIN public.products p USING (product_id)
JOIN public.categories c USING (category_id)
GROUP BY c.category_name, year ORDER BY c.category_name, year;

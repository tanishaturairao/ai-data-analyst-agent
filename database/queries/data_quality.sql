-- Each result must be zero. Foreign keys/checks also enforce row-level integrity.
SELECT 'orphan_products' AS check_name, count(*) AS violations
FROM public.products p LEFT JOIN public.categories c USING (category_id) WHERE c.category_id IS NULL
UNION ALL
SELECT 'orphan_orders', count(*) FROM public.orders o LEFT JOIN public.customers c USING (customer_id) WHERE c.customer_id IS NULL
UNION ALL
SELECT 'orphan_item_orders', count(*) FROM public.order_items i LEFT JOIN public.orders o USING (order_id) WHERE o.order_id IS NULL
UNION ALL
SELECT 'orphan_item_products', count(*) FROM public.order_items i LEFT JOIN public.products p USING (product_id) WHERE p.product_id IS NULL
UNION ALL
SELECT 'orders_before_signup', count(*) FROM public.orders o JOIN public.customers c USING (customer_id) WHERE o.order_date < c.signup_date
UNION ALL
SELECT 'invalid_line_totals', count(*) FROM public.order_items WHERE quantity <= 0 OR unit_price < 0 OR discount_amount < 0 OR line_total <> quantity * unit_price - discount_amount
UNION ALL
SELECT 'invalid_order_totals', count(*) FROM public.orders o LEFT JOIN (
    SELECT order_id, sum(line_total) AS subtotal FROM public.order_items GROUP BY order_id
) i USING (order_id)
WHERE i.subtotal IS NULL OR o.discount_amount > i.subtotal OR o.total_amount <> i.subtotal + o.shipping_amount - o.discount_amount
UNION ALL
SELECT 'revenue_allocation_mismatch', count(*) FROM public.orders o LEFT JOIN (
    SELECT order_id, sum(net_revenue) AS revenue FROM public.delivered_item_revenue GROUP BY order_id
) r USING (order_id)
WHERE o.order_status = 'delivered' AND (r.revenue IS NULL OR r.revenue <> o.total_amount - o.shipping_amount)
UNION ALL
SELECT 'negative_allocated_revenue', count(*) FROM public.delivered_item_revenue WHERE net_revenue < 0;

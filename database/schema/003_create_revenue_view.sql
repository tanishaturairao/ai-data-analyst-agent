-- A view stores a query, not duplicate data. Delivered merchandise revenue excludes shipping.
-- Allocate order discounts in whole paise using largest remainders, so all groups reconcile exactly.
CREATE VIEW public.delivered_item_revenue AS
WITH proportions AS (
    SELECT i.*, o.customer_id, o.order_date, o.payment_method,
           o.discount_amount AS order_discount,
           CASE WHEN sum(i.line_total) OVER (PARTITION BY i.order_id) = 0 THEN 0
                ELSE o.discount_amount * 100 * i.line_total /
                     sum(i.line_total) OVER (PARTITION BY i.order_id) END AS exact_discount_paise
    FROM public.order_items i JOIN public.orders o USING (order_id)
    WHERE o.order_status = 'delivered'
), ranked AS (
    SELECT *, floor(exact_discount_paise) AS base_paise,
           row_number() OVER (PARTITION BY order_id
                              ORDER BY exact_discount_paise - floor(exact_discount_paise) DESC,
                                       order_item_id) AS remainder_rank
    FROM proportions
)
SELECT order_item_id, order_id, product_id, customer_id, order_date, payment_method,
       quantity, line_total,
       ((base_paise + CASE WHEN remainder_rank <= order_discount * 100 -
         sum(base_paise) OVER (PARTITION BY order_id) THEN 1 ELSE 0 END) / 100)::NUMERIC(14,2)
         AS allocated_order_discount,
       (line_total - (base_paise + CASE WHEN remainder_rank <= order_discount * 100 -
         sum(base_paise) OVER (PARTITION BY order_id) THEN 1 ELSE 0 END) / 100)::NUMERIC(14,2)
         AS net_revenue
FROM ranked;

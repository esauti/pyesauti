# 06 – Event Types Reference

All 225 canonical event types are available as members of the `EventType` enum. Use these instead of raw strings to benefit from IDE autocompletion and to avoid typos.

```python
from esauti import EventType

client.events.send(EventType.CUSTOMER_CREATED, customer={"id": "cus_001"})
```

You can also use the string value directly:

```python
client.events.send("customer.created", customer={"id": "cus_001"})
```

The special `EventType.CUSTOM` member (`"custom"`) is always available for non-registry events and bypasses field validation.

---

## Enum name convention

Registry event IDs are converted to enum names by:
1. Converting to uppercase
2. Replacing `.` and `-` with `_`

Example: `order.partially_refunded` → `EventType.ORDER_PARTIALLY_REFUNDED`

---

## Groups

### Identity & Customer

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CUSTOMER_CREATED` | `customer.created` | A customer record was created in an external system. |
| `EventType.CUSTOMER_UPDATED` | `customer.updated` | A customer profile or attributes were updated. |
| `EventType.CUSTOMER_DELETED` | `customer.deleted` | A customer record was deleted or anonymized. |
| `EventType.CUSTOMER_MERGED` | `customer.merged` | Two or more customer records were merged into one. |
| `EventType.CUSTOMER_IDENTIFIED` | `customer.identified` | An anonymous profile was matched to a known customer. |
| `EventType.CUSTOMER_LOGIN` | `customer.login` | A customer successfully signed in. |
| `EventType.CUSTOMER_LOGOUT` | `customer.logout` | A customer signed out of an app or website. |
| `EventType.CUSTOMER_PASSWORD_RESET_REQUESTED` | `customer.password_reset_requested` | A customer requested a password reset. |
| `EventType.CUSTOMER_PASSWORD_RESET_COMPLETED` | `customer.password_reset_completed` | A customer completed the password reset flow. |
| `EventType.CUSTOMER_EMAIL_VERIFIED` | `customer.email_verified` | A customer verified their email address. |
| `EventType.CUSTOMER_PHONE_VERIFIED` | `customer.phone_verified` | A customer verified their phone number. |
| `EventType.CUSTOMER_CONSENTED` | `customer.consented` | A customer granted a consent requested by the business. |
| `EventType.CUSTOMER_UNSUBSCRIBED` | `customer.unsubscribed` | A customer opted out of a communication channel or audience. |
| `EventType.CUSTOMER_RESUBSCRIBED` | `customer.resubscribed` | A customer opted back into a communication channel or audience. |
| `EventType.CUSTOMER_SEGMENT_ENTERED` | `customer.segment_entered` | A customer entered a business-defined segment or audience. |
| `EventType.CUSTOMER_SEGMENT_EXITED` | `customer.segment_exited` | A customer left a business-defined segment or audience. |

**Required for all Identity & Customer events:** `occurred_at`, `source`, `customer.id`

### Lead & Form

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.LEAD_CREATED` | `lead.created` | A new lead was created. _(also requires: `entity.id`)_ |
| `EventType.LEAD_UPDATED` | `lead.updated` | A lead record was updated. _(also requires: `entity.id`)_ |
| `EventType.LEAD_QUALIFIED` | `lead.qualified` | A lead was marked as qualified. _(also requires: `entity.id`)_ |
| `EventType.LEAD_DISQUALIFIED` | `lead.disqualified` | A lead was marked as not qualified. _(also requires: `entity.id`)_ |
| `EventType.LEAD_CONVERTED` | `lead.converted` | A lead was converted into a customer, contact, or deal. _(also requires: `entity.id`)_ |
| `EventType.FORM_VIEWED` | `form.viewed` | A form was displayed to a visitor or customer. _(also requires: `entity.id`)_ |
| `EventType.FORM_STARTED` | `form.started` | A user started interacting with a form. _(also requires: `entity.id`)_ |
| `EventType.FORM_SUBMITTED` | `form.submitted` | A form was successfully submitted. _(also requires: `entity.id`, `properties.form_id`, `properties.form_name`)_ |
| `EventType.FORM_ABANDONED` | `form.abandoned` | A form was started but not submitted within the expected time. _(also requires: `entity.id`)_ |
| `EventType.SURVEY_SUBMITTED` | `survey.submitted` | A survey or feedback form was submitted. _(also requires: `entity.id`)_ |
| `EventType.QUIZ_COMPLETED` | `quiz.completed` | A quiz or assessment flow was completed. _(also requires: `entity.id`)_ |

**Required for all Lead & Form events:** `occurred_at`, `source`, `entity.id`

### Commerce – Browse & Product

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.PRODUCT_VIEWED` | `product.viewed` | A product detail was viewed. _(also requires: `entity.id`)_ |
| `EventType.PRODUCT_CLICKED` | `product.clicked` | A product card or product link was clicked. _(also requires: `entity.id`)_ |
| `EventType.PRODUCT_SEARCHED` | `product.searched` | A product search was performed. _(also requires: `entity.id`)_ |
| `EventType.PRODUCT_SHARED` | `product.shared` | A product was shared with another person or channel. _(also requires: `entity.id`)_ |
| `EventType.PRODUCT_REVIEWED` | `product.reviewed` | A review or rating was submitted for a product. _(also requires: `entity.id`)_ |
| `EventType.PRODUCT_COMPARED` | `product.compared` | A product was compared with other products. _(also requires: `entity.id`)_ |
| `EventType.PRODUCT_WISHLISTED` | `product.wishlisted` | A product was added to a wishlist or favorites list. _(also requires: `entity.id`)_ |
| `EventType.COLLECTION_VIEWED` | `collection.viewed` | A collection, listing, or merchandising page was viewed. _(also requires: `entity.id`)_ |
| `EventType.CATEGORY_VIEWED` | `category.viewed` | A product category page was viewed. _(also requires: `entity.id`)_ |
| `EventType.PRICE_DROP_DETECTED` | `price_drop.detected` | A tracked product dropped in price. _(also requires: `entity.id`)_ |
| `EventType.BACK_IN_STOCK_DETECTED` | `back_in_stock.detected` | A previously unavailable product became available again. _(also requires: `entity.id`)_ |

**Required for all Commerce – Browse & Product events:** `occurred_at`, `source`, `entity.id`

### Cart & Checkout

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CART_CREATED` | `cart.created` | A new cart was created. _(also requires: `entity.id`)_ |
| `EventType.CART_UPDATED` | `cart.updated` | Items, quantities, or values changed in a cart. _(also requires: `entity.id`)_ |
| `EventType.CART_ABANDONED` | `cart.abandoned` | A cart was left without checkout or purchase completion. _(also requires: `entity.id`)_ |
| `EventType.CART_RECOVERED` | `cart.recovered` | A previously abandoned cart re-entered checkout or was purchased. _(also requires: `entity.id`)_ |
| `EventType.CHECKOUT_STARTED` | `checkout.started` | The checkout flow was started. _(also requires: `entity.id`)_ |
| `EventType.CHECKOUT_UPDATED` | `checkout.updated` | Information in the checkout flow was changed. _(also requires: `entity.id`)_ |
| `EventType.CHECKOUT_STEP_COMPLETED` | `checkout.step_completed` | A specific checkout step was completed. _(also requires: `entity.id`)_ |
| `EventType.CHECKOUT_ABANDONED` | `checkout.abandoned` | Checkout was started but not completed. _(also requires: `entity.id`)_ |
| `EventType.CHECKOUT_COMPLETED` | `checkout.completed` | Checkout completed successfully. _(also requires: `entity.id`)_ |

**Required for all Cart & Checkout events:** `occurred_at`, `source`, `entity.id`

### Order & Fulfillment

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.ORDER_CREATED` | `order.created` | A new order was created. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_UPDATED` | `order.updated` | An order was updated after creation. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_PAID` | `order.paid` | Payment for an order was successfully collected. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_AUTHORIZED` | `order.authorized` | Payment authorization was obtained for an order. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_COMPLETED` | `order.completed` | The order reached its completed business state. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_CANCELLED` | `order.cancelled` | An order was cancelled before completion. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_REFUNDED` | `order.refunded` | An order was fully refunded. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_PARTIALLY_REFUNDED` | `order.partially_refunded` | An order was partially refunded. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_FULFILLMENT_STARTED` | `order.fulfillment_started` | Order fulfillment or preparation started. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_SHIPPED` | `order.shipped` | The order was shipped to the customer. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_DELIVERED` | `order.delivered` | The order was marked as delivered. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_RETURN_REQUESTED` | `order.return_requested` | The customer requested a return. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_RETURNED` | `order.returned` | The returned goods were received or validated. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |
| `EventType.ORDER_EXCHANGE_REQUESTED` | `order.exchange_requested` | The customer requested an exchange. _(also requires: `entity.id`, `properties.currency`, `properties.value`)_ |

**Required for all Order & Fulfillment events:** `occurred_at`, `source`, `entity.id`, `properties.currency`, `properties.value`

### Payment & Invoice

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.PAYMENT_CREATED` | `payment.created` | A payment record or payment attempt was created. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_SUCCEEDED` | `payment.succeeded` | A payment completed successfully. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_FAILED` | `payment.failed` | A payment attempt failed. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_PENDING` | `payment.pending` | A payment is pending confirmation or settlement. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_CANCELLED` | `payment.cancelled` | A payment attempt was cancelled. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_REFUNDED` | `payment.refunded` | A payment was refunded. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_DISPUTED` | `payment.disputed` | A payment was disputed or charged back. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_DISPUTE_WON` | `payment.dispute_won` | A payment dispute was resolved in favor of the business. _(also requires: `entity.id`)_ |
| `EventType.PAYMENT_DISPUTE_LOST` | `payment.dispute_lost` | A payment dispute was lost by the business. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_CREATED` | `invoice.created` | A new invoice was created. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_UPDATED` | `invoice.updated` | An invoice was updated. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_SENT` | `invoice.sent` | An invoice was sent to the payer. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_PAID` | `invoice.paid` | An invoice was fully paid. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_PAYMENT_FAILED` | `invoice.payment_failed` | An attempt to collect payment for an invoice failed. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_OVERDUE` | `invoice.overdue` | An invoice passed its due date without payment. _(also requires: `entity.id`)_ |
| `EventType.INVOICE_VOIDED` | `invoice.voided` | An invoice was voided or canceled. _(also requires: `entity.id`)_ |

**Required for all Payment & Invoice events:** `occurred_at`, `source`, `entity.id`

### Subscription & Recurring Billing

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.SUBSCRIPTION_CREATED` | `subscription.created` | A recurring subscription was created. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_TRIAL_STARTED` | `subscription.trial_started` | A subscription trial period started. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_TRIAL_ENDING` | `subscription.trial_ending` | A subscription trial is approaching its end. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_ACTIVATED` | `subscription.activated` | A subscription became active. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_UPDATED` | `subscription.updated` | A subscription's plan, quantity, or settings changed. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_PAUSED` | `subscription.paused` | A subscription was paused. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_RESUMED` | `subscription.resumed` | A paused subscription resumed. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_RENEWED` | `subscription.renewed` | A subscription was renewed for a new billing cycle. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_PAYMENT_FAILED` | `subscription.payment_failed` | A recurring payment for a subscription failed. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_CANCELLED` | `subscription.cancelled` | A subscription was cancelled. _(also requires: `entity.id`)_ |
| `EventType.SUBSCRIPTION_EXPIRED` | `subscription.expired` | A subscription ended because it was not renewed or reactivated. _(also requires: `entity.id`)_ |

**Required for all Subscription & Recurring Billing events:** `occurred_at`, `source`, `entity.id`

### Quote, Offer & Promotion

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.QUOTE_CREATED` | `quote.created` | A quote or estimate was created. _(also requires: `entity.id`)_ |
| `EventType.QUOTE_SENT` | `quote.sent` | A quote was sent to the prospect or customer. _(also requires: `entity.id`)_ |
| `EventType.QUOTE_ACCEPTED` | `quote.accepted` | A quote was accepted. _(also requires: `entity.id`)_ |
| `EventType.QUOTE_REJECTED` | `quote.rejected` | A quote was rejected or declined. _(also requires: `entity.id`)_ |
| `EventType.OFFER_CREATED` | `offer.created` | A commercial offer was created. _(also requires: `entity.id`)_ |
| `EventType.OFFER_VIEWED` | `offer.viewed` | A commercial offer was viewed. _(also requires: `entity.id`)_ |
| `EventType.OFFER_ACCEPTED` | `offer.accepted` | A commercial offer was accepted. _(also requires: `entity.id`)_ |
| `EventType.OFFER_REDEEMED` | `offer.redeemed` | An offer, voucher, or coupon was redeemed. _(also requires: `entity.id`)_ |
| `EventType.COUPON_APPLIED` | `coupon.applied` | A coupon or discount code was applied. _(also requires: `entity.id`)_ |
| `EventType.COUPON_REJECTED` | `coupon.rejected` | A coupon or discount code was rejected or invalid. _(also requires: `entity.id`)_ |
| `EventType.PROMOTION_ENTERED` | `promotion.entered` | A customer entered a promotion or campaign window. _(also requires: `entity.id`)_ |
| `EventType.PROMOTION_EXITED` | `promotion.exited` | A customer exited or completed a promotion window. _(also requires: `entity.id`)_ |

**Required for all Quote, Offer & Promotion events:** `occurred_at`, `source`, `entity.id`

### CRM & Pipeline

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CONTACT_CREATED` | `contact.created` | A CRM contact was created. _(also requires: `entity.id`)_ |
| `EventType.CONTACT_UPDATED` | `contact.updated` | A CRM contact was updated. _(also requires: `entity.id`)_ |
| `EventType.COMPANY_CREATED` | `company.created` | A CRM company/account was created. _(also requires: `entity.id`)_ |
| `EventType.COMPANY_UPDATED` | `company.updated` | A CRM company/account was updated. _(also requires: `entity.id`)_ |
| `EventType.DEAL_CREATED` | `deal.created` | A new sales deal or opportunity was created. _(also requires: `entity.id`)_ |
| `EventType.DEAL_UPDATED` | `deal.updated` | A sales deal or opportunity was updated. _(also requires: `entity.id`)_ |
| `EventType.DEAL_STAGE_CHANGED` | `deal.stage_changed` | A deal moved from one pipeline stage to another. _(also requires: `entity.id`)_ |
| `EventType.DEAL_WON` | `deal.won` | A deal was marked as won. _(also requires: `entity.id`)_ |
| `EventType.DEAL_LOST` | `deal.lost` | A deal was marked as lost. _(also requires: `entity.id`)_ |
| `EventType.TASK_CREATED` | `task.created` | A CRM task was created. _(also requires: `entity.id`)_ |
| `EventType.TASK_COMPLETED` | `task.completed` | A CRM task was completed. _(also requires: `entity.id`)_ |
| `EventType.NOTE_CREATED` | `note.created` | A note or timeline activity was created. _(also requires: `entity.id`)_ |
| `EventType.OWNER_ASSIGNED` | `owner.assigned` | A record was assigned to an owner, rep, or agent. _(also requires: `entity.id`)_ |

**Required for all CRM & Pipeline events:** `occurred_at`, `source`, `entity.id`

### Support & Service

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CASE_OPENED` | `case.opened` | A support case was opened. _(also requires: `entity.id`)_ |
| `EventType.CASE_UPDATED` | `case.updated` | A support case was updated. _(also requires: `entity.id`)_ |
| `EventType.CASE_ASSIGNED` | `case.assigned` | A support case was assigned to an agent or team. _(also requires: `entity.id`)_ |
| `EventType.CASE_ESCALATED` | `case.escalated` | A support case was escalated. _(also requires: `entity.id`)_ |
| `EventType.CASE_PENDING` | `case.pending` | A support case entered a pending or waiting state. _(also requires: `entity.id`)_ |
| `EventType.CASE_RESOLVED` | `case.resolved` | A support case was resolved. _(also requires: `entity.id`)_ |
| `EventType.CASE_CLOSED` | `case.closed` | A support case was formally closed. _(also requires: `entity.id`)_ |
| `EventType.TICKET_CREATED` | `ticket.created` | A support ticket was created. _(also requires: `entity.id`)_ |
| `EventType.TICKET_UPDATED` | `ticket.updated` | A support ticket was updated. _(also requires: `entity.id`)_ |
| `EventType.TICKET_ASSIGNED` | `ticket.assigned` | A support ticket was assigned. _(also requires: `entity.id`)_ |
| `EventType.TICKET_ESCALATED` | `ticket.escalated` | A support ticket was escalated. _(also requires: `entity.id`)_ |
| `EventType.TICKET_SOLVED` | `ticket.solved` | A support ticket was solved. _(also requires: `entity.id`)_ |
| `EventType.TICKET_CLOSED` | `ticket.closed` | A support ticket was closed. _(also requires: `entity.id`)_ |
| `EventType.CHAT_STARTED` | `chat.started` | A support or sales chat session started. _(also requires: `entity.id`)_ |
| `EventType.CHAT_ENDED` | `chat.ended` | A support or sales chat session ended. _(also requires: `entity.id`)_ |
| `EventType.CSAT_SUBMITTED` | `csat.submitted` | A customer satisfaction score or comment was submitted. _(also requires: `entity.id`)_ |

**Required for all Support & Service events:** `occurred_at`, `source`, `entity.id`

### Appointment & Booking

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.APPOINTMENT_BOOKED` | `appointment.booked` | An appointment or booking was created. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_CONFIRMED` | `appointment.confirmed` | An appointment was confirmed. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_REMINDER_DUE` | `appointment.reminder_due` | An appointment reminder is due based on schedule. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_RESCHEDULED` | `appointment.rescheduled` | An appointment was moved to another time. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_CANCELLED` | `appointment.cancelled` | An appointment was cancelled. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_CHECKED_IN` | `appointment.checked_in` | The attendee checked in for the appointment. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_COMPLETED` | `appointment.completed` | The appointment took place and was completed. _(also requires: `entity.id`, `properties.start_at`)_ |
| `EventType.APPOINTMENT_NO_SHOW` | `appointment.no_show` | The attendee did not show up for the appointment. _(also requires: `entity.id`, `properties.start_at`)_ |

**Required for all Appointment & Booking events:** `occurred_at`, `source`, `entity.id`, `properties.start_at`

### Education

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.COURSE_ENROLLED` | `course.enrolled` | A person enrolled in a course or learning program. _(also requires: `entity.id`)_ |
| `EventType.LESSON_STARTED` | `lesson.started` | A lesson or module was started. _(also requires: `entity.id`)_ |
| `EventType.LESSON_COMPLETED` | `lesson.completed` | A lesson or module was completed. _(also requires: `entity.id`)_ |
| `EventType.ASSESSMENT_STARTED` | `assessment.started` | An assessment or exam was started. _(also requires: `entity.id`)_ |
| `EventType.ASSESSMENT_COMPLETED` | `assessment.completed` | An assessment or exam was completed. _(also requires: `entity.id`)_ |
| `EventType.CERTIFICATE_EARNED` | `certificate.earned` | A certificate, badge, or credential was earned. _(also requires: `entity.id`)_ |

**Required for all Education events:** `occurred_at`, `source`, `entity.id`

### Media & Content

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CONTENT_VIEWED` | `content.viewed` | A piece of content was viewed. _(also requires: `entity.id`)_ |
| `EventType.CONTENT_CLICKED` | `content.clicked` | A content card, article, or media entry was clicked. _(also requires: `entity.id`)_ |
| `EventType.CONTENT_DOWNLOADED` | `content.downloaded` | A downloadable asset was downloaded. _(also requires: `entity.id`)_ |
| `EventType.CONTENT_SHARED` | `content.shared` | A piece of content was shared. _(also requires: `entity.id`)_ |
| `EventType.VIDEO_STARTED` | `video.started` | Video playback started. _(also requires: `entity.id`)_ |
| `EventType.VIDEO_COMPLETED` | `video.completed` | Video playback reached completion. _(also requires: `entity.id`)_ |
| `EventType.WEBINAR_REGISTERED` | `webinar.registered` | A user registered for a webinar or live session. _(also requires: `entity.id`)_ |
| `EventType.WEBINAR_ATTENDED` | `webinar.attended` | A registered user attended the webinar. _(also requires: `entity.id`)_ |
| `EventType.WEBINAR_MISSED` | `webinar.missed` | A registered user did not attend the webinar. _(also requires: `entity.id`)_ |
| `EventType.ARTICLE_READ` | `article.read` | An article was consumed to the defined completion threshold. _(also requires: `entity.id`)_ |

**Required for all Media & Content events:** `occurred_at`, `source`, `entity.id`

### Mobile & App Engagement

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.APP_INSTALLED` | `app.installed` | The mobile app was installed. |
| `EventType.APP_UPDATED` | `app.updated` | The mobile app was updated. |
| `EventType.APP_OPENED` | `app.opened` | The app was opened by a user. |
| `EventType.APP_BACKGROUNDED` | `app.backgrounded` | The app moved to background state. |
| `EventType.APP_UNINSTALLED` | `app.uninstalled` | The app was removed from the device. |
| `EventType.SCREEN_VIEWED` | `screen.viewed` | A mobile app screen or view was displayed. |
| `EventType.APP_DIALOG_SHOWN` | `app.dialog_shown` | An in-app dialog, modal, or prompt was shown. |
| `EventType.APP_DIALOG_DISMISSED` | `app.dialog_dismissed` | An in-app dialog, modal, or prompt was dismissed. |
| `EventType.APP_SHARED` | `app.shared` | App content or the app itself was shared. |
| `EventType.DEEP_LINK_OPENED` | `deep_link.opened` | A deep link opened the app or a destination inside it. |
| `EventType.SESSION_STARTED` | `session.started` | An app or web session started. |
| `EventType.SESSION_ENDED` | `session.ended` | An app or web session ended. |

**Required for all Mobile & App Engagement events:** `occurred_at`, `source`

### Messaging & Notification

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.MESSAGE_SENT` | `message.sent` | A generic outbound message was sent. _(also requires: `entity.id`)_ |
| `EventType.MESSAGE_DELIVERED` | `message.delivered` | A generic outbound message was delivered. _(also requires: `entity.id`)_ |
| `EventType.MESSAGE_FAILED` | `message.failed` | A generic outbound message failed. _(also requires: `entity.id`)_ |
| `EventType.MESSAGE_BOUNCED` | `message.bounced` | A generic outbound message bounced or could not be accepted. _(also requires: `entity.id`)_ |
| `EventType.MESSAGE_COMPLAINED` | `message.complained` | The recipient complained about a message. _(also requires: `entity.id`)_ |
| `EventType.MESSAGE_OPENED` | `message.opened` | A message was opened when the channel supports opens. _(also requires: `entity.id`)_ |
| `EventType.MESSAGE_CLICKED` | `message.clicked` | A link in a message was clicked. _(also requires: `entity.id`)_ |
| `EventType.EMAIL_SENT` | `email.sent` | An email was sent. _(also requires: `entity.id`)_ |
| `EventType.EMAIL_DELIVERED` | `email.delivered` | An email was delivered. _(also requires: `entity.id`)_ |
| `EventType.EMAIL_BOUNCED` | `email.bounced` | An email bounced. _(also requires: `entity.id`)_ |
| `EventType.EMAIL_OPENED` | `email.opened` | An email was opened. _(also requires: `entity.id`)_ |
| `EventType.EMAIL_CLICKED` | `email.clicked` | A link inside an email was clicked. _(also requires: `entity.id`)_ |
| `EventType.SMS_SENT` | `sms.sent` | An SMS message was sent. _(also requires: `entity.id`)_ |
| `EventType.SMS_DELIVERED` | `sms.delivered` | An SMS message was delivered. _(also requires: `entity.id`)_ |
| `EventType.SMS_FAILED` | `sms.failed` | An SMS message failed. _(also requires: `entity.id`)_ |
| `EventType.SMS_CLICKED` | `sms.clicked` | A tracked link in an SMS was clicked. _(also requires: `entity.id`)_ |
| `EventType.WHATSAPP_SENT` | `whatsapp.sent` | A WhatsApp message was sent. _(also requires: `entity.id`)_ |
| `EventType.WHATSAPP_DELIVERED` | `whatsapp.delivered` | A WhatsApp message was delivered. _(also requires: `entity.id`)_ |
| `EventType.WHATSAPP_READ` | `whatsapp.read` | A WhatsApp message was marked as read. _(also requires: `entity.id`)_ |
| `EventType.WHATSAPP_REPLIED` | `whatsapp.replied` | A recipient replied on WhatsApp. _(also requires: `entity.id`)_ |
| `EventType.TELEGRAM_SENT` | `telegram.sent` | A Telegram message was sent. _(also requires: `entity.id`)_ |
| `EventType.TELEGRAM_DELIVERED` | `telegram.delivered` | A Telegram message was delivered when that status is available. _(also requires: `entity.id`)_ |
| `EventType.TELEGRAM_REPLIED` | `telegram.replied` | A recipient replied on Telegram. _(also requires: `entity.id`)_ |
| `EventType.PUSH_SENT` | `push.sent` | A push notification was sent. _(also requires: `entity.id`)_ |
| `EventType.PUSH_RECEIVED` | `push.received` | A push notification was received on the device. _(also requires: `entity.id`)_ |
| `EventType.PUSH_OPENED` | `push.opened` | A push notification was opened. _(also requires: `entity.id`)_ |
| `EventType.PUSH_DISMISSED` | `push.dismissed` | A push notification was dismissed. _(also requires: `entity.id`)_ |
| `EventType.NOTIFICATION_SENT` | `notification.sent` | A generic notification was sent. _(also requires: `entity.id`)_ |
| `EventType.NOTIFICATION_RECEIVED` | `notification.received` | A generic notification was received. _(also requires: `entity.id`)_ |
| `EventType.NOTIFICATION_OPENED` | `notification.opened` | A generic notification was opened. _(also requires: `entity.id`)_ |
| `EventType.NOTIFICATION_CLICKED` | `notification.clicked` | A generic notification was clicked. _(also requires: `entity.id`)_ |

**Required for all Messaging & Notification events:** `occurred_at`, `source`, `entity.id`

### Website & Conversion

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.PAGE_VIEWED` | `page.viewed` | A website page was viewed. |
| `EventType.CTA_CLICKED` | `cta.clicked` | A call-to-action button or link was clicked. |
| `EventType.SEARCH_PERFORMED` | `search.performed` | A site or app search was performed. |
| `EventType.SIGNUP_STARTED` | `signup.started` | A registration or signup flow was started. |
| `EventType.SIGNUP_COMPLETED` | `signup.completed` | A registration or signup flow was completed. |
| `EventType.REGISTRATION_COMPLETED` | `registration.completed` | A registration was completed. |
| `EventType.LEAD_CAPTURED` | `lead.captured` | A visitor became a captured lead. |
| `EventType.DEMO_REQUESTED` | `demo.requested` | A demo request was submitted. |
| `EventType.TRIAL_STARTED` | `trial.started` | A trial of a product or service was started. |
| `EventType.TRIAL_CONVERTED` | `trial.converted` | A trial user converted to a paid or committed state. |
| `EventType.REFERRAL_INVITED` | `referral.invited` | A referral invitation was sent. |
| `EventType.REFERRAL_CONVERTED` | `referral.converted` | A referred person converted. |

**Required for all Website & Conversion events:** `occurred_at`, `source`

### Loyalty & Advocacy

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.LOYALTY_JOINED` | `loyalty.joined` | A customer joined a loyalty program. _(also requires: `entity.id`)_ |
| `EventType.LOYALTY_POINTS_EARNED` | `loyalty.points_earned` | A customer earned loyalty points. _(also requires: `entity.id`, `properties.currency`)_ |
| `EventType.LOYALTY_POINTS_REDEEMED` | `loyalty.points_redeemed` | A customer redeemed loyalty points. _(also requires: `entity.id`, `properties.currency`)_ |
| `EventType.REVIEW_REQUESTED` | `review.requested` | A review request was sent to a customer. _(also requires: `entity.id`)_ |
| `EventType.REVIEW_SUBMITTED` | `review.submitted` | A customer submitted a review. _(also requires: `entity.id`)_ |
| `EventType.NPS_SUBMITTED` | `nps.submitted` | An NPS score or comment was submitted. _(also requires: `entity.id`)_ |
| `EventType.REFERRAL_SHARED` | `referral.shared` | A referral link or code was shared. _(also requires: `entity.id`)_ |
| `EventType.REFERRAL_REDEEMED` | `referral.redeemed` | A referral link or code was redeemed. _(also requires: `entity.id`, `properties.currency`)_ |

**Required for all Loyalty & Advocacy events:** `occurred_at`, `source`, `entity.id`

### Consent & Compliance

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CONSENT_GRANTED` | `consent.granted` | A consent was granted for a purpose or channel. |
| `EventType.CONSENT_WITHDRAWN` | `consent.withdrawn` | A previously granted consent was withdrawn. |
| `EventType.PREFERENCE_UPDATED` | `preference.updated` | Communication or privacy preferences were updated. |
| `EventType.PRIVACY_REQUEST_CREATED` | `privacy_request.created` | A data subject or privacy request was created. |
| `EventType.PRIVACY_REQUEST_COMPLETED` | `privacy_request.completed` | A data subject or privacy request was completed. |

**Required for all Consent & Compliance events:** `occurred_at`, `source`, `customer.id`

### Custom Object / Fallback

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.OBJECT_CREATED` | `object.created` | A generic object was created in a connected system. _(also requires: `entity.type`, `entity.id`)_ |
| `EventType.OBJECT_UPDATED` | `object.updated` | A generic object was updated in a connected system. _(also requires: `entity.type`, `entity.id`)_ |
| `EventType.OBJECT_DELETED` | `object.deleted` | A generic object was deleted in a connected system. _(also requires: `entity.type`, `entity.id`)_ |
| `EventType.OBJECT_STATUS_CHANGED` | `object.status_changed` | A generic object changed status in a connected system. _(also requires: `entity.type`, `entity.id`)_ |

**Required for all Custom Object / Fallback events:** `occurred_at`, `source`, `entity.type`, `entity.id`

### Custom (bypass validation)

| Enum member | Value | Description |
|-------------|-------|-------------|
| `EventType.CUSTOM` | `custom` | Freeform event — no field validation is applied. |

---

## Next steps

→ [07 – Error Handling](07-error-handling.md)


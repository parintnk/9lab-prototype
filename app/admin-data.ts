// Admin tab content (English source; translated through i18n/*.json). Screenshots are real pages of the shop's admin panel
// (../website, dev data) saved in public/admin/. Re-shoot them when the admin changes (see NOTES.md).
export type Shot = { file: string; label: string };
export type AdminSection = { id: string; group: string; name: string; text: string; can: string[]; shots: Shot[] };

export const GROUPS = ['Overview', 'Sales', 'Catalog', 'Content', 'Store'];

export const SECTIONS: AdminSection[] = [
  { id: 'dashboard', group: 'Overview', name: 'Dashboard', text: 'Sales at a glance and what needs action today.',
    can: ['Switch between the last 7, 30 and 90 days, compared with the period before', 'See revenue, orders, average order value and parcels still waiting to ship', 'Spot refunds waiting to be paid back and products running out', 'See top products, payment and shipping mix, new members and coupon use'],
    shots: [{ file: 'dashboard', label: 'Dashboard' }] },
  { id: 'orders', group: 'Sales', name: 'Orders', text: 'Every order from payment to pickup.',
    can: ['Find an order by number, phone, email or name; filter by status', 'Move an order to In transit, Arrived or Picked up and add the tracking number', 'Print shipping labels and packing slips for many orders at once', 'Cancel an order, handle returns and mark refunds as paid back', 'Leave an internal note only the team sees', 'Issue the e-invoice and create the 7-ELEVEN shipment (once the accounts are connected)'],
    shots: [{ file: 'orders', label: 'Order list' }, { file: 'order-detail', label: 'One order' }] },
  { id: 'members', group: 'Sales', name: 'Members', text: 'The people who signed up.',
    can: ['Search members by phone or name', 'See a member’s profile, orders, points and coupons', 'Give or take points, with a reason the member can see', 'Give a member a coupon'],
    shots: [{ file: 'members', label: 'Member list' }, { file: 'member-detail', label: 'One member' }] },
  { id: 'coupons', group: 'Sales', name: 'Coupons', text: 'Discount codes and free gifts.',
    can: ['Create a coupon: percent off, amount off, free shipping or a free gift', 'Set minimum spend, shipping method, start and end time', 'Choose whether shoppers can claim it from My coupon or need the code', 'Switch it on or off without deleting it; see claimed, used and discount given'],
    shots: [{ file: 'coupons', label: 'Coupon list' }, { file: 'coupon-detail', label: 'One coupon' }] },
  { id: 'addons', group: 'Sales', name: 'Add-on deals', text: 'Special prices shown in the cart.',
    can: ['Pick a product option and set a deal price below the normal price', 'The deal shows in the cart of anyone who already has something else in it'],
    shots: [{ file: 'addons', label: 'Add-on deals' }] },
  { id: 'products', group: 'Catalog', name: 'Products', text: 'What the shop sells.',
    can: ['Edit name, web address, short description, category and skin types', 'Upload and drag photos into order; the first is the cover', 'Set options (sizes or sets) with price, compare-at price and stock', 'Write the expandable detail rows, and choose how each is shown on desktop: text, key benefits, steps or tags', 'Hide a product from the shop without deleting it'],
    shots: [{ file: 'products', label: 'Product list' }, { file: 'product-detail', label: 'One product' }] },
  { id: 'categories', group: 'Catalog', name: 'Categories', text: 'The menu and filters shoppers browse by.',
    can: ['Add, edit, hide and delete categories, with sub-categories', 'Drag to reorder; the shop menu follows this order'],
    shots: [{ file: 'categories', label: 'Categories' }] },
  { id: 'reviews', group: 'Catalog', name: 'Reviews', text: 'What shoppers wrote about products.',
    can: ['New reviews go live straight away', 'Hide a review to take it off the shop and out of the star average, without losing it; show it again any time', 'Filter All, Visible or Hidden'],
    shots: [{ file: 'reviews', label: 'Reviews' }] },
  { id: 'notify', group: 'Catalog', name: 'Notify me', text: 'Shoppers waiting for a sold-out item.',
    can: ['See how many people are waiting and for which products', 'See products that are back in stock but still listed here', 'Members find them marked “Back!” in their Back in stock tab'],
    shots: [{ file: 'notify', label: 'Notify me' }] },
  { id: 'home', group: 'Content', name: 'Home page', text: 'The blocks on the home page, in order.',
    can: ['Add, reorder, hide and delete blocks: hero slides, trust strip, banners, products, feature, categories', 'Hero slides: picture, link, small heading, title, text and button label (all editable)', 'Trust strip: up to four short points with an icon each', 'Preview before the change goes live'],
    shots: [{ file: 'home', label: 'Home blocks' }, { file: 'home-hero', label: 'Hero slides' }, { file: 'home-trust', label: 'Trust strip' }] },
  { id: 'content', group: 'Content', name: 'Announcement & menus', text: 'What shoppers see around every page.',
    can: ['Announcement bar lines (up to 10, link optional)', 'Welcome popup: title, text, button, on or off', 'Popular searches, social links, member menu and footer links'],
    shots: [{ file: 'content', label: 'Announcement & menus' }] },
  { id: 'pages', group: 'Content', name: 'Pages', text: 'About, Customer info, Shipping & returns, FAQ, Privacy.',
    can: ['Write a page with headings, paragraphs and bullet lists', 'Switch a page on when it is ready; a draft is invisible to shoppers', 'Add a new page and link it from the footer'],
    shots: [{ file: 'pages', label: 'Pages' }, { file: 'page-edit', label: 'One page' }] },
  { id: 'settings', group: 'Store', name: 'Settings', text: 'Shipping prices and the purchase notice.',
    can: ['Set the 7-ELEVEN pickup fee, the home delivery fee and the free-shipping amount', 'Edit the notice shown above the Place order button', 'New prices apply to new orders only; placed orders keep their price'],
    shots: [{ file: 'settings', label: 'Settings' }] },
];

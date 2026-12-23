# UAE source review · 2026-12-18 UTC

Checked [website terms](https://www.propertyfinder.com/ae/terms-and-conditions/)
and [robots.txt](https://www.propertyfinder.ae/robots.txt) via HTTP. The terms
prohibit automated access, retrieval, scraping and indexing. The wildcard
robots group excludes /ajax/, /en/search?*, /ar/search?*, search-v2 and
numerous filter queries including price and bedrooms. Other paths confer
no permission.

The terms restrict modifications and using photos separately from accompanying
text. No independent permission was established to collect image URLs or
plans, download and store files, make thumbnails, display separately, or
redistribute publicly. These uses require a separate grant.
Obtain written rights for each use, check retention and attribution terms,
and reassess rules before implementing a live adapter. An API key alone
does not establish database or redistribution rights.

Use synthetic examples or a separately licensed, pre-screened export.
Optional private image processing requires an independently authorized
HTTPS asset host and a license permitting storage, resizing and prototype
display. Only original synthetic placeholders are supplied for public use.

## Access scope

The operator confirmed authorization for live access. The agreement's exact
endpoint and quota were not supplied. Use only the channel covered by that
agreement. API access alone does not authorize HTML scraping. The public
terms and image restrictions above still apply outside any specific grant.
The default delay is a local safeguard, not a published provider quota.

## Dubai detail pilot findings

Inspected the Dubai sale search HTML and two linked /en/plp/buy/ pages
using verified HTTPS. The page-supplied JSON contains property data under
searchResult.listings[].property and propertyResult.property. The numeric
property.id matches the detail URL. Do not use the different opaque listing_id
to replace existing identities. No private API, agent object or gallery of
nearby buildings is needed. Use the operator's grant for detail pages and
specific storage purposes. No general reuse rights follow from this review.

Search included typed locations, features, description, explicit completion,
furnishing, location coordinates, amenity names and four image previews per
sampled card. Two of five cards had floor plan links. Detail galleries offered
30 and 13 property images, including larger full variants. These are provider
renditions. Original camera files were not established. Location coordinates
may describe the building or neighborhood. Neither detail verified a handover
date. A land listing lacked bedroom and bathroom counts. Never infer these.

Metadata retention, downloading and public display are separate permissions.
Only store URLs with the relevant grant. No general permission to download property
assets or redistribute them publicly has been established. The pilot does
neither. Public terms and independent licensed feed requirements still apply.

## Private photo pilot

The five pilot records have 20 saved JPEG preview URLs. Metadata access
does not establish download, retention, derivative or redistribution rights.
The separate Run-Photos launcher downloads eligible saved previews
directly. It retains existing license metadata and leaves unknown rights
unknown. Download success establishes no permission for redistribution.
The listing collector makes no PF image requests.

## Dubai Marina

The Dubai Marina apartment results link to two- and three-bedroom categories
under /en/buy/dubai/. Verified both categories and the linked second page for
three bedrooms. The wildcard rules allow standalone page pagination and
restrict filtered search and ordering parameters. The Marina command uses
only the public category paths and linked standalone page numbers. Quotas,
price, readiness and newest ordering are evaluated locally. Operator permission
must cover this scope. No public redistribution is inferred.

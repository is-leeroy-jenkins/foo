![](https://github.com/is-leeroy-jenkins/foo/blob/main/resources/images/foo-apikeys.png)

___


### AirNow API

- AirNow provides U.S. air quality observations, forecasts, and related information reported by participating monitoring agencies. Applications can use it to display the Air Quality Index (AQI) and pollutant conditions for a location, support public-health dashboards, or compare current readings with forecast conditions. The linked page is for requesting access; the available products and request details depend on the service and key provided.
- [Air Now API](https://docs.airnowapi.org/account/request/)

### Aviation Stack API

- Aviationstack offers aviation data for applications that need to look up flights, airports, airlines, aircraft, routes, or schedules. Depending on plan and endpoint, responses can include flight identifiers, departure and arrival information, status, and airport or airline details. Common uses include flight tracking, travel dashboards, operational reporting, and aviation data enrichment; access limits and available data vary by subscription tier.
- [Aviation Stack API](https://aviationstack.com/signup/free/monthly)

### Astronomy API

- Astronomy API provides astronomical calculations and data that can be used to build sky, calendar, and educational applications. Its services include information and calculations related to the Sun, Moon, planets, and other celestial objects, such as position, illumination, phase, and rise or set times. Requests generally depend on a date, time, and geographic location, so results can be tailored to a specific observer.
- [Astronomy API](https://astronomyapi.com/auth/signup)

### Claude AI

- Anthropic’s Claude API lets applications send prompts and supported content to Claude models and receive generated responses. It is used for conversational interfaces, document analysis, summarization, extraction, coding assistance, and other language tasks; supported inputs and features depend on the selected model and API endpoint. The supplied link is specifically for API key administration, where account holders can create and manage credentials; it is not the general API reference.
- [Claude AI API](https://platform.claude.com/docs/en/api/admin/api_keys)

### ChromaDB

- Chroma is an open-source vector database with hosted cloud options for organizing and querying embeddings alongside documents and metadata. Applications commonly use it to store text chunks or other records, apply similarity search, filter matches by metadata, and retrieve relevant context for search or retrieval-augmented generation. The linked guide focuses on getting started with Chroma Cloud; local and self-hosted deployments may use different connection and operational settings.
- [ChromaDB API](https://docs.trychroma.com/cloud/getting-started)

### CDC

- The CDC data portal exposes public-health datasets published by the U.S. Centers for Disease Control and Prevention. Depending on the dataset, users can explore or retrieve measures related to disease, health behavior, mortality, environmental health, and public-health programs. Many datasets use Socrata’s API conventions, allowing applications to filter, select, aggregate, and page through records; the portal login link is for account access and does not itself describe a particular dataset endpoint.
- [CDC API](https://data.cdc.gov/login)

### EPA ECHO Web Services

- EPA’s Enforcement and Compliance History Online (ECHO) services support searches and analysis of facilities regulated under environmental programs. Data can help users examine facility identity, permits, inspections, violations, enforcement actions, and compliance history, subject to the coverage and definitions of the underlying program datasets. Developers can use the services for environmental research, screening, maps, and reporting. The supplied api.data.gov link is for requesting an API key, not the ECHO endpoint documentation.
- [ECHO Web](https://api.data.gov/signup/)

### EPA Facility Registry Service API

- EPA’s Facility Registry Service (FRS) helps identify facilities and connect facility records across environmental programs. It can support searches by facility name, address, geographic area, or registry identifier, and can return information such as location, registry IDs, and program-system associations. FRS is useful when joining or reconciling environmental records that may refer to the same site in different systems. The supplied link is the general api.data.gov key-registration page.
- [Facility Registry Service API](https://api.data.gov/signup/)

### EPA I-Waste API

- EPA’s I-Waste services are associated with information and tools for managing waste-related data. Depending on the specific service and available endpoints, applications may use such data to look up waste facilities, regulated activities, or records relevant to waste management and environmental analysis. The supplied api.data.gov link is a general API-key registration page, so developers should consult the I-Waste service documentation to confirm its current endpoint, data coverage, and authentication requirements before implementation.
- [I-Waste](https://api.data.gov/signup/)

### EPA Envirofacts

- EPA Envirofacts provides access to environmental information from EPA databases through searchable services and datasets. Depending on the selected subject area, users can retrieve or analyze information about facilities, regulated programs, environmental releases, pollutants, and related records. It is useful for research, public-information tools, and environmental data integration. The supplied link is for api.data.gov registration; it does not identify which Envirofacts dataset or query endpoint an application should use.
- [Envirofacts](https://api.data.gov/signup/)

### GOV INFO

- GovInfo provides official U.S. Government publications in digital formats, with collections covering materials such as congressional publications, bills, the Congressional Record, the Federal Register, presidential documents, and agency publications. Its API can help applications search for publications, retrieve package or document metadata, and locate downloadable content. It is useful for legislative research, government-document libraries, and automated monitoring. The linked page explains how to request API access.
- [Gov Info API](https://www.govinfo.gov/api-signup)

### Google Geolocation

- The Google Maps Platform Geolocation API estimates a device’s location from network signals supplied by the client, such as nearby Wi-Fi access points and cellular information. It can return an approximate latitude and longitude with an accuracy estimate, which can help when a device lacks a usable GPS fix or location permission. It is not an address lookup service: applications typically use geocoding separately when they need a human-readable address.
- [Google Geolocation API](https://developers.google.com/maps/documentation/geolocation/overview)

### Google Maps

- Google Maps URLs let applications create links that open Google Maps at a place, search result, route, or directions view. They are useful for sending a user to a map without embedding a map SDK or directly querying a maps data endpoint; links can include destinations, origins, travel modes, and place identifiers as supported by the URL format. The supplied page documents URL construction, while other Google Maps Platform APIs have separate credentials and billing requirements.
- [Google Maps API](https://developers.google.com/maps/documentation/urls/get-started)

### Google Weather

- The Google Maps Platform Weather API provides location-based weather data for applications, including current conditions, forecasts, and historical information through supported endpoints. Developers can use it to add weather context to maps, travel tools, dashboards, and location-aware services. Requests use a geographic location and may support options such as time range or forecast duration depending on the endpoint. The linked page covers obtaining an API key and enabling access in a Google Cloud project.
- [Google Weather API](https://developers.google.com/maps/documentation/weather/get-api-key)

### Google Geocoding

- Google’s Geocoding API translates addresses and place descriptions into coordinates and can translate coordinates into formatted addresses through reverse geocoding. Applications use it to locate user-entered addresses on a map, normalize location inputs, label map coordinates, or support routing and geographic analysis. Results may include multiple address components and place identifiers; developers should handle ambiguous matches and observe Google’s usage, billing, and data-storage terms. The linked page explains API key setup.
- [Google Geocoding API](https://developers.google.com/maps/documentation/geocoding/guides-v3/get-api-key)

### Gemini AI

- Google’s Gemini API provides model access for generative tasks involving text and, depending on model and endpoint, images, audio, video, and other supported content. Applications can use it for chat, summarization, question answering, extraction, classification, and multimodal understanding or generation. Developers choose a model and send structured requests with prompts and generation settings; supported capabilities, limits, and safety controls vary by model. The supplied link is the Google AI Studio API-key page.
- [Gemini AI API](https://aistudio.google.com/api-keys?)

### Geoapify

- Geoapify offers location and mapping APIs that can support geocoding, reverse geocoding, place search, routing, map tiles, and address autocomplete. A typical application can turn an address into coordinates, find nearby points of interest, calculate a route, or display a map using the provider’s services. Each capability has its own endpoint and request parameters, and plan limits may apply. The linked documentation is the starting point for endpoint details, authentication, and examples.
- [Geoapify API](https://apidocs.geoapify.com/)

### Google Custom Search Engine

- Google’s Custom Search JSON API returns web search results from a Programmable Search Engine configured by the developer. It can be used to add a search box to an application, limit results to selected sites, or retrieve result titles, snippets, and URLs for display. Requests require the search engine identifier and an API key, and usage quotas and configuration affect results. The linked page describes the API and its request model.
- [Google Custom Search Engine API](https://developers.google.com/custom-search/v1/introduction)

### Grokipedia

- The supplied URL opens an xAI account page; it does not point to documentation for a distinct public Grokipedia API. Grokipedia is a knowledge site associated with xAI, while xAI separately offers a developer API for supported Grok models. If the intended task is to query Grokipedia content programmatically, confirm that an official endpoint and access terms are available rather than treating the xAI account page as API documentation.
- [Grokipedia / xAI account](https://accounts.x.ai/account)

### Grok XAI

- xAI’s API provides programmatic access to supported Grok models. Applications can use the models for conversational responses, content generation, analysis, and other capabilities exposed by the current API. Requests typically include a model, messages or input, and optional generation settings; available model names and features can change, so clients should follow the current xAI documentation. The supplied account link is where a user can access account and credential settings, rather than a direct API reference.
- [xAI API](https://accounts.x.ai/account)

### HHS Health Data

- HealthData.gov is a catalog and access point for health-related datasets published by U.S. Department of Health and Human Services agencies and partners. It can help researchers, analysts, and application developers discover datasets, review their descriptions and update information, and download or query data where an API is provided. The available fields, formats, and access methods differ across datasets. The supplied link is a portal login page, not documentation for one unified API.
- [HealthData.gov](https://healthdata.gov/login)

### Hugging Face

- Hugging Face hosts machine-learning models, datasets, and developer tools, and offers APIs for working with supported hosted services. Developers may use its Hub APIs to search repositories and inspect model or dataset metadata, or use inference services to submit inputs to hosted models where enabled. The exact endpoint, authentication, and usage limits depend on the product and repository. The supplied homepage is a general entry point; it is not a specific API reference or key-creation page.
- [Hugging Face API](https://huggingface.co/)

### IP Info

- IPinfo provides IP address and network intelligence, including geolocation and network ownership details such as organization or autonomous system information. Depending on the endpoint and plan, it can also provide information relevant to privacy detection, hosted services, or carrier networks. Applications commonly use these results for analytics, localization, fraud signals, or network troubleshooting, with care not to treat IP-derived location as precise device GPS. The signup page leads to account access and API credentials.
- [IP Info API](https://ipinfo.io/signup)

### Jina AI

- Jina AI provides developer APIs for AI and information-retrieval tasks. Its services have included text embeddings, reranking search results, and tools that process web pages or documents into content suitable for downstream retrieval and language-model workflows. Developers can use these capabilities to build semantic search and retrieval-augmented generation pipelines. Available products, request formats, model choices, and quotas depend on the current Jina offering and account plan.
- [Jina AI API](https://jina.ai/api-dashboard/)

### LangSmith

- LangSmith is an observability and evaluation platform for applications built with language models and agents. It can capture traces of application runs, record inputs and outputs, help inspect latency and errors, organize datasets, and evaluate changes against example tasks. Teams use it to debug chains and agents, compare prompts or models, and monitor quality over time. The linked page is the LangSmith service and account entry point; API and SDK setup details are documented separately.
- [LangSmith API](https://smith.langchain.com/?utm_source=docs&utm_medium=cta&utm_campaign=langsmith-signup)

### LlamaIndex

- LlamaIndex provides tools for connecting private or external data to language-model applications, including parsing, indexing, retrieval, and query workflows. LlamaParse is its document-parsing service for extracting structured or text content from supported files, which can then be indexed or passed into downstream retrieval pipelines. The supplied link is specifically for obtaining a LlamaParse API key; it does not describe every LlamaIndex library or hosted service.
- [LlamaIndex API](https://developers.llamaindex.ai/llamaparse/general/api_key/)

### Mistral AI

- Mistral AI’s API provides access to supported Mistral models and related services for language and other AI tasks. Applications can use the API for chat and text generation, structured outputs, embeddings, and additional capabilities exposed by the current product. A request usually selects a model and supplies messages or input plus optional controls; model availability and endpoint features vary. The supplied link is an authentication page for the Mistral platform, where users can sign in to manage access.
- [Mistral AI API](https://v2.auth.mistral.ai/login?flow=93cd89ac-fb49-4ed7-ac7d-4357537c9ffc)

### NASA FIRMS

- NASA’s Fire Information for Resource Management System (FIRMS) distributes satellite-derived active-fire and thermal-anomaly information. Its data can help users monitor fire activity, support incident awareness, build maps, and analyze fire observations over time. The supplied page is for requesting a map key used by FIRMS services; it is distinct from the documentation describing available data feeds, geographic coverage, latency, and download formats.
- [NASA FIRMS API](https://firms.modaps.eosdis.nasa.gov/usfs/api/map_key/)

### NASA

- NASA’s API portal provides access to a collection of NASA data services, including imagery, astronomy, Earth science, and mission-related information. Developers can use individual endpoints to retrieve items such as astronomy images, rover photos, or other datasets, depending on the service. Each API has its own parameters, response structure, and data scope; the portal key is commonly used for services that require authentication. The linked page is the main API catalog and key request entry point.
- [NASA API](https://api.nasa.gov/)

### NASA OSDR

- NASA’s Open Science Data Repository (OSDR) enables the reuse of comprehensive, multi-modal space life science data.	
- [NASA OSDR API](https://visualization.osdr.nasa.gov/biodata/api/)		


### News API

- NewsAPI.org provides endpoints for searching news articles and retrieving headlines from supported sources. Applications can use filters such as query terms, date ranges, language, source, or country where supported to build news search, monitoring, and topic dashboards. Responses generally include article metadata and links to source content; API access does not necessarily grant rights to republish full article text. The registration page is used to create an account and obtain credentials, with plan limits applying.
- [News API](https://newsapi.org/register)

### OpenAI

- The OpenAI API gives applications access to OpenAI models and services through programmatic requests. Depending on the selected model and endpoint, developers can build text and multimodal interactions, generate images, create embeddings, transcribe or synthesize audio, and use other supported capabilities. API requests use project credentials and are billed or limited according to the account’s plan and usage. The supplied link opens the API key management page; endpoint and model details are in the platform documentation.
- [OpenAI API](https://platform.openai.com/api-keys)

### Open Weather Map

- OpenWeather provides APIs for current weather conditions, forecasts, historical weather, and related meteorological information. Applications can request data by coordinates, place name, or other supported location identifiers and use it for dashboards, alerts, travel tools, or location-aware services. Available products and historical depth vary by endpoint and subscription. Developers should check units, timestamps, response fields, and licensing or plan limits for the specific service they integrate.
- [Open Weather API](https://openweathermap.org/api)

### OpenSky

- The OpenSky Network provides aircraft surveillance data, including live or recent state vectors and historical flight information through supported services. Researchers and developers can use the data to visualize aircraft positions, analyze flight paths, or study air traffic patterns. Coverage depends on receiver availability and the requested time or region, and some endpoints have authentication or access restrictions. The linked page describes the API and its data access; returned observations should be interpreted with those coverage limits in mind.
- [OpenSky API](https://opensky-network.org/data/api)

### OpenAQ

- OpenAQ aggregates and makes accessible air quality observations from monitoring networks around the world. Its API can support searches for locations, monitoring sites, sensors, and pollutant measurements, enabling maps, research datasets, and air quality comparisons across places and time. Coverage and measurement frequency depend on the contributing source, so records may differ in availability and metadata. The linked documentation explains API key use and how to query the platform’s current API.
- [OpenAQ API](https://docs.openaq.org/using-the-api/api-key)

### PurpleAir

- PurpleAir provides access to measurements collected by its network of community and other air quality sensors. The API can be used to find sensors and retrieve measurements such as particulate matter readings and sensor metadata for mapping, local monitoring, or analysis. Sensor placement, calibration, environmental conditions, and data availability affect how measurements should be interpreted. The linked dashboard is used to manage API keys; developers should consult PurpleAir’s API documentation for fields and access limits.
- [PurpleAir API](https://develop.purpleair.com/dashboards/keys)

### Pinecone

- Pinecone is a managed vector database for storing and searching embedding vectors together with identifiers and metadata. Applications commonly use it for semantic search, recommendation, retrieval-augmented generation, and other nearest-neighbor workloads. Its APIs support operations such as creating indexes, upserting records, querying for similar vectors, and managing resources, depending on the API surface and version. The supplied page describes an administrative API operation for creating an API key; data-plane access and index configuration are documented separately.
- [Pinecone API](https://docs.pinecone.io/reference/api/2025-04/admin/create_api_key)

### Socrata

- Socrata APIs expose data published on Socrata-powered open-data portals. The Socrata Open Data API (SODA) supports querying datasets with parameters for filtering, selecting fields, sorting, and limiting results, while other interfaces support publishing and data management for authorized users. Developers can use it to build searchable public-data applications or retrieve records for analysis. Authentication and application tokens affect rate limits and permissions; the linked overview explains API key concepts.
- [Socrata API](https://dev.socrata.com/docs/other/api-keys#?route=overview)

### Stadia Maps API

- Stadia Maps offers mapping services for applications, including map tiles and related location capabilities such as geocoding or routing through supported products. Developers can use these services to render maps, locate addresses, and provide route or place context in web and mobile applications. The exact service, endpoint, attribution terms, and authentication requirements depend on the product selected. The signup page is the account entry point; the provider documentation should be consulted for implementation details and plan limits.
- [Stadia Maps API](https://client.stadiamaps.com/signup/)

### TheNewsAPI

- TheNewsAPI provides news search and article data through endpoints that can return stories from supported sources and regions. Applications may use query terms, dates, categories, language, or country filters, depending on the endpoint, to build news monitoring and discovery features. Results generally provide article metadata and links rather than granting publication rights to third-party content. The registration page is where developers create an account and obtain an API key; request limits and data access depend on the plan.
- [TheNewsAPI](https://www.thenewsapi.com/register)

### US Congress

- The Congress.gov API provides structured information about U.S. congressional activity. Depending on endpoint, applications can retrieve records about bills, members, committees, congressional sessions, and related legislative materials. It is useful for legislative research, bill tracking, public-information tools, and analysis of congressional actions. Requests use an API key and may return paginated results, so clients should follow the current endpoint documentation and handle updates, identifiers, and dates consistently.
- [Congress API](https://api.congress.gov/sign-up/)

### US Census Data

- The Census Bureau API provides access to population, demographic, economic, housing, and geographic statistics from many Census Bureau programs. Users select a dataset and requested variables, then apply geographic filters such as state, county, or census tract to retrieve structured results. It is commonly used for maps, community profiles, research, and government or business analysis. A key can increase access thresholds for some datasets; available variables and geography depend on the selected data program.
- [Census API](https://api.census.gov/data/key_signup.html)

### USGS Water Data API

- The USGS Water Data API provides water observations and site information collected and maintained by the U.S. Geological Survey and its partners. Depending on the endpoint and data service, users can retrieve measurements such as streamflow, water level, groundwater conditions, and related time-series or site metadata. It supports hydrology research, monitoring dashboards, and water-resource analysis. Data availability, units, and reporting intervals vary by site and measurement, so clients should retain the associated metadata when interpreting results.
- [USGS API](https://api.waterdata.usgs.gov/signup/)

### Weaviate

- Weaviate is a vector database that stores objects and can index vector representations for similarity search. Applications use it for semantic retrieval, hybrid search, recommendations, and retrieval-augmented generation, with object properties and metadata available for filtering. Depending on configuration, vectors may be supplied by the application or produced through integrated modules. The supplied page explains how to retrieve a Weaviate Cloud API key and endpoint; cluster setup and schema details are covered in the broader documentation.
- [Weaviate API](https://docs.weaviate.io/cloud/manage-clusters/connect#retrieve-your-api-key-and-rest-endpoint)

### Weather API

- WeatherAPI.com offers weather data services for current conditions, forecasts, historical observations, and related location information. Applications can request weather by place name, coordinates, or supported location identifiers and use the responses in planning tools, dashboards, alerts, and travel or logistics workflows. Endpoint options determine the forecast period and historical data available. The signup page is for creating an account and obtaining an API key; limits and product availability depend on the selected plan.
- [Weather API](https://www.weatherapi.com/signup.aspx)

### World News API

- World News API provides endpoints for searching and retrieving news content and related metadata from sources around the world. Depending on the endpoint and plan, developers can filter by query, date, location, language, or other available criteria and build news discovery or monitoring features. Results should be treated as references to publisher content; access to an API response does not automatically grant rights to republish articles. The dashboard link is for account access and key management.
- [WorldNews API](https://worldnewsapi.com/console/#Dashboard)

### Wikipedia

- Wikimedia’s APIs provide programmatic access to Wikipedia and other Wikimedia project content. Depending on the API, applications can search pages, retrieve page extracts or structured metadata, inspect revisions, and access other project data. Common uses include research tools, knowledge interfaces, and content discovery. Developers should identify the appropriate API for their task and follow Wikimedia’s usage guidance, including attribution and caching requirements. The linked page is the general getting-started guide.
- [Wikipedia API](https://www.mediawiki.org/wiki/Wikimedia_APIs/Get_started)

### Weather API

- WeatherAPI’s API Explorer is an interactive reference for inspecting available endpoints, request parameters, and example responses. It helps developers understand how to request current weather, forecasts, historical weather, astronomy data, or other supported services and what fields may be returned. The explorer is documentation and testing support, not a separate weather data provider or signup page; real requests still require an account key and are subject to the account’s plan limits.
- [The Weather API](https://www.weatherapi.com/api-explorer.aspx)

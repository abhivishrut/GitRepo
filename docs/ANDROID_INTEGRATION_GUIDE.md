# Android Integration Guide (Java + XML)

## Base URL
Set one HTTPS base URL after hosting, such as https://YOUR-DOMAIN/. Keep it in one app configuration constant.

## Retrofit service
    public interface Git1ApiService {
        @GET("api/v1/app/home.json")
        Call<ApiResponse<HomeData>> getHome();

        @GET("api/v1/repositories/details/{slug}.json")
        Call<ApiResponse<RepositoryDetail>> getRepository(@Path("slug") String slug);

        @GET("api/v1/categories/index.json")
        Call<ApiResponse<CategoryIndex>> getCategories();

        @GET("api/v1/search/index.json")
        Call<ApiResponse<SearchIndex>> getSearchIndex();

        @GET("api/v1/daily/{year}/{month}/{date}.json")
        Call<ApiResponse<DailyEdition>> getDailyEdition(
            @Path("year") String year, @Path("month") String month, @Path("date") String date);
    }

## Generic response model
    public class ApiResponse<T> {
        @SerializedName("apiVersion") public String apiVersion;
        @SerializedName("success") public boolean success;
        @SerializedName("generatedAt") public String generatedAt;
        @SerializedName("data") public T data;
        @SerializedName("pagination") public Pagination pagination;
        @SerializedName("metadata") public Map<String, Object> metadata;
    }

## Retrofit setup
    Retrofit retrofit = new Retrofit.Builder()
        .baseUrl("https://YOUR-DOMAIN/")
        .addConverterFactory(GsonConverterFactory.create())
        .client(new OkHttpClient.Builder().build())
        .build();
    Git1ApiService service = retrofit.create(Git1ApiService.class);

## Models and parsing
Create Java model classes matching data, overview, technicalSpecifications, githubStatistics, installationGuide, codeExamples, resources and maintenance. Use @SerializedName and treat optional fields as nullable.

## Search
Download search/index.json and filter items locally by normalized searchText, category, language, difficulty and repository type. For large datasets, fetch pages incrementally.

## Offline
Cache home, categories, search index, repository details and daily editions with Room. Show cache time and offline state. Refresh with WorkManager and exponential backoff.

## Error handling
Handle HTTP errors, malformed JSON, timeouts and offline state. Fall back to cached content. A static JSON API has no dynamic search endpoint and no authenticated write API; publishing is done by committing updated files to the static host.

## Deep links
Use Android App Links or a Git1 URI scheme for repository and daily-edition detail screens. Open GitHub and documentation links externally or in a Custom Tab.

## Historical Trending and category collections

Use GET api/v1/historical-trending/archive-index.json to populate the historical calendar. Each month contains available snapshot dates and a path to that date's JSON file. Missing dates are explicit gaps; do not render them as days with zero repositories.

Use GET api/v1/historical-trending/daily/{year}/{month}/{date}.json to load all repositories from a selected historical day. The record contains languageGroups and a repositories array with fullName, description, language, rankInLanguage, repositoryUrl, images.ownerAvatarUrl, images.repositoryPreviewUrl, and sourceFileUrl.

Use GET api/v1/historical-trending/repositories/index.json followed by its paged paths to browse unique repositories and their observed history. Some records include a detailPath when the same repository is present in the richer category catalogue; otherwise open the upstream GitHub URL or display the available historical summary.

Use GET api/v1/repositories/collections/index.json for the categories list, then load repositories/collections/category-{category-slug}.json for category repository cards.

For images, load images.repositoryPreviewUrl first, then fallback to images.ownerAvatarUrl and a local placeholder. Treat remote image URLs as third-party content and do not assume every social preview is available.

Historical Trending is a third-party archive and must be labelled separately from Git1's own Repo of the Day content.


## Reading full repository guides

Load repositories/documentation/index.json, then fetch the documentationPath for a repository. This resource uses a standard API envelope; the data object contains readme.content, additionalDocuments, sections and codeExamples. Repository detail JSON has extracted installation, usage, configuration, feature, troubleshooting and contribution sections where those headings were found upstream.


## Free & Public APIs directory

Load public-apis/index.json and public-apis/categories/index.json. Each category path returns an API list; each API detailPath returns authentication source value, normalized auth type, HTTPS and CORS indicators, provider documentation URL, optional Postman link, source provenance and general integration checks. Filter by authentication, HTTPS and CORS locally. Check the provider docs for exact endpoints, request parameters and schemas; the source directory does not include those details.


## Trendshift rankings integration

Use the top-level archive index to populate Day, Week, Month and Year tabs. Then load the corresponding timeframe index and period snapshot. Each period payload contains rankingFilters; each filter provides languageFilter and a ranked repositories array. Respect isPartialPeriod to label in-progress weeks, months and years.

Example Retrofit methods:

    @GET("api/v1/trendshift-rankings/index.json")
    Call<ApiResponse<TrendshiftRankingsIndex>> getTrendshiftRankingsIndex();

    @GET("api/v1/trendshift-rankings/{timeframe}/index.json")
    Call<ApiResponse<TrendshiftTimeframeIndex>> getTrendshiftTimeframeIndex(
        @Path("timeframe") String timeframe);

    @GET("api/v1/trendshift-rankings/{timeframe}/{periodKey}.json")
    Call<ApiResponse<TrendshiftPeriod>> getTrendshiftPeriod(
        @Path("timeframe") String timeframe,
        @Path("periodKey") String periodKey);

Use repository detailPath to load the complete ranking appearance history. The AI/ML list is keyword-based discovery and should be labelled accordingly.

## Category and subcategory navigation

Load api/v1/categories/index.json to display categories and subcategories. Load api/v1/categories/subcategories/index.json for the complete subcategory list, then fetch the resource in each entry's path. Category cards are in api/v1/repositories/collections/category-{category-slug}.json. Use repository detailPath for a full record and documentationContent.documentationPath for the upstream README and guides.

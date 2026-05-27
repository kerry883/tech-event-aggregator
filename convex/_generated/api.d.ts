/* eslint-disable */
/**
 * Generated `api` utility.
 *
 * THIS CODE IS AUTOMATICALLY GENERATED.
 *
 * To regenerate, run `npx convex dev`.
 * @module
 */

import type * as actions from "../actions.js";
import type * as mutations from "../mutations.js";
import type * as scraperUtils from "../scraperUtils.js";
import type * as scrappers_devpost from "../scrappers/devpost.js";
import type * as scrappers_luma from "../scrappers/luma.js";
import type * as scrappers_mlh from "../scrappers/mlh.js";

import type {
  ApiFromModules,
  FilterApi,
  FunctionReference,
} from "convex/server";

declare const fullApi: ApiFromModules<{
  actions: typeof actions;
  mutations: typeof mutations;
  scraperUtils: typeof scraperUtils;
  "scrappers/devpost": typeof scrappers_devpost;
  "scrappers/luma": typeof scrappers_luma;
  "scrappers/mlh": typeof scrappers_mlh;
}>;

/**
 * A utility for referencing Convex functions in your app's public API.
 *
 * Usage:
 * ```js
 * const myFunctionReference = api.myModule.myFunction;
 * ```
 */
export declare const api: FilterApi<
  typeof fullApi,
  FunctionReference<any, "public">
>;

/**
 * A utility for referencing Convex functions in your app's internal API.
 *
 * Usage:
 * ```js
 * const myFunctionReference = internal.myModule.myFunction;
 * ```
 */
export declare const internal: FilterApi<
  typeof fullApi,
  FunctionReference<any, "internal">
>;

export declare const components: {};

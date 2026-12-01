-- Copyright 2026 Snowflake Inc.
-- SPDX-License-Identifier: Apache-2.0
--
-- Licensed under the Apache License, Version 2.0 (the "License");
-- you may not use this file except in compliance with the License.
-- You may obtain a copy of the License at
--
--     http://www.apache.org/licenses/LICENSE-2.0
--
-- Unless required by applicable law or agreed to in writing, software
-- distributed under the License is distributed on an "AS IS" BASIS,
-- WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
-- See the License for the specific language governing permissions and
-- limitations under the License.

/*******************************************************************************
 * VOLTSTREAM EV OPE - TEARDOWN SCRIPT
 * 
 * Purpose: Completely removes the VoltStream EV OPE Intelligent Jidoka demo
 * 
 * Usage:
 *   1. Run this entire script in Snowsight to remove all demo objects
 * 
 * WARNING: This will permanently delete:
 *   - All tables and 5M+ rows of data
 *   - Cortex Search service
 *   - Cortex Agent
 *   - Streamlit application
 *   - 2 Notebooks
 *   - Git integration
 *   - Entire VOLTSTREAM_EV_OPE database
 *   - VOLTSTREAM_EV_OPE_WH warehouse
 *   - VOLTSTREAM_EV_OPE_ROLE role
 * 
 ******************************************************************************/

USE ROLE ACCOUNTADMIN;

--------------------------------------------------------------------------------
-- DELETE IN REVERSE ORDER (dependencies first)
-- Using ACCOUNTADMIN throughout so teardown works even if role is missing
--------------------------------------------------------------------------------

-- Drop database and everything inside it (tables, stages, agents, notebooks, streamlit, etc.)
-- Note: Dropping the database will also drop any agents defined within it
DROP DATABASE IF EXISTS VOLTSTREAM_EV_OPE CASCADE;

-- Drop warehouse
DROP WAREHOUSE IF EXISTS VOLTSTREAM_EV_OPE_WH;

-- Drop API integration
DROP API INTEGRATION IF EXISTS VOLTSTREAM_EV_OPE_GIT_API_INTEGRATION;

-- Drop demo role
DROP ROLE IF EXISTS VOLTSTREAM_EV_OPE_ROLE;

--------------------------------------------------------------------------------
-- TEARDOWN COMPLETE
--------------------------------------------------------------------------------

SELECT '✅ Teardown Complete - All VoltStream EV OPE demo objects have been removed' as STATUS;

/*******************************************************************************
 * ✅ TEARDOWN COMPLETE
 * 
 * All VoltStream EV OPE demo objects removed successfully.
 * 
 * To reinstall: Run scripts/setup.sql
 ******************************************************************************/

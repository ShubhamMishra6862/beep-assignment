# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.  
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

Deployed App: https://beep-assignment-phi.vercel.app/

## Implementation 

- Implemented search query capability where the search query is flexible to handle 'search by cities' or 'search by role' separately.
- Implemented Ratelimiter for backend endpoints so that those endpoints be previented from abuse
- Implemented pagination so that search query can be scalable and faster to process the data in future if we have millions of record.
- Used FastAPI for backend because it has high performance and integration is faster for iterative development.

## Work Approach
- The three failing testcases got fixed and works fine and the fix were optimized to handle edge cases. Example to identify the role is fresher or not we could have taken first string but I fixed it by taking the lowest value present so that we can handle data like 'experience: 2-0'.
- ### Raw work proof
  - The Development was mostly focused on making the application more flexible scalable on correct part not overengineering. The mindset was to create a service that handles the incoming user, iterative development be easy and remains robust. 
  - To cerate Search query funcitonality I decided to have proper contract for request and reponse like ResquestDTO so that we can establish a loose coupling between our endpoint layer and service layer.
    <img width="1033" height="630" alt="Screenshot 2026-12-10 at 6 45 39 PM" src="https://github.com/user-attachments/assets/eed649af-1670-4f07-8e8a-6f8ca8db0b7f" />
  - After implementing Cors I checked whether the Cors issue will occur or not and also I made Cors flexible to be configured using environment vairable preventing redundant and uneccesary commits 
    <img width="976" height="592" alt="Screenshot 2026-12-10 at 6 50 53 PM" src="https://github.com/user-attachments/assets/0e64bf20-d3ff-42cd-b791-b1efd2d43df8" />
  - To make the search query lightweight and sbcalable I decided to go with pagination and also calibrated such that request call should be less.
    <img width="997" height="630" alt="Screenshot 2026-12-10 at 6 55 50 PM" src="https://github.com/user-attachments/assets/c0d54ea7-e2d4-452c-a466-bd9f94054d71" />
    <img width="993" height="629" alt="Screenshot 2026-12-10 at 6 56 35 PM" src="https://github.com/user-attachments/assets/1e2fed4a-b08c-4d7c-9218-35195df5c9ed" />
  - Frontend was kept simple and the more focus was on the fast rendering of our data and refined to handle negative cases like 0 result and validation.
    <img width="1036" height="555" alt="Screenshot 2026-12-10 at 8 01 40 PM" src="https://github.com/user-attachments/assets/df9cb264-f5d9-4d02-94f8-f836596aa411" />
##  Problems Faced
- First part was identifying the project's criteria whether which technology / stack I should use and it should be ready for future requirements.
  - I decide that the app should be robuts and fast to respond.
  - The reponse should be faster(the project is read heavy) and the project should be light weight, thats why I choose FASTAPI.
  - Also The Frontend was considered after deciding which framework is lightweight, easy to deploy and flexible to design/upgrade, here REACTJs and Tailwind CSS comes in picture.
  - The other problem I faced was my frontend was requesting whole dataset when the app starts this can be good for 326 datasets and in millions application will load slow.
    Ans: Implement Pagination so that on start dataset will be pulled in shards according to the needs and the Pagination functionality should be user freidnly in navigation from one page to another.\
  - The App is going to be deployed and the biggest fear will be of DoS attack to our resources to make it overload.
    Ans: That why the rate limiter was implented globally on all apps. We cauld have implemented rate limiter using Api Gateway but thats only needed when you have mulitple instances and it is a small project
  - While Dpeloying on vercel I Faced CORS issue even after implementing and testing CORS in local
    Ans: For this I handled this by test which service is giving CORS denial.
    - Backend was not allowing frontend. But it was working fine in local environemnt. So Might be configuration issue on vercel related to settings and environment.
    - The main issue first we identified was vercel authentication was not allowing the commincation so we disabled that extra security set by default.
      ```curl -i -X OPTIONS \
        "https://beep-assignment-backend-9fob6qa2g-shubhammishra6862-7805.vercel.app/cities" \
        -H "Origin: https://beep-assignment-phi.vercel.app" \
        -H "Access-Control-Request-Method: GET"
        HTTP/2 302 
        cache-control: no-store, max-age=0
        content-type: text/plain
        date: Wed, 09 Dec 2026 19:58:03 GMT
        location: https://vercel.com/sso-api?url=https%3A%2F%2Fbeep-assignment-backend-9fob6qa2g-shubhammishra6862-7805.vercel.app%2Fcities&nonce=183d6bc568fa30cedc7f0720315e18976116b8b8c96ac2b8ec530a5f0bf07f4f
        server: Vercel
        set-cookie: _vercel_sso_nonce=2bfa63fe23d9e57138d6293a15db5ec6bd1ded2a710bfcda; Max-Age=3600; Path=/; Secure; HttpOnly; SameSite=Lax
        strict-transport-security: max-age=63072000; includeSubDomains; preload
        x-frame-options: DENY  
        x-robots-tag: noindex
        x-vercel-id: bom1::xqlrz-1796846283394-70328ba1b61f

        Protected by Vercel Authentication
        To access this deployment with an authenticated Vercel CLI, run: vercel curl <deployment-url>
        With an authorized Vercel MCP connection (https://mcp.vercel.com), call web_fetch_vercel_url with url set to the full deployment URL.```
    - The next issue was that frontend link was not configured correctly so corrected that and I was able to populate data in frontend     
          
## How to start the app locally:  

Backend: `uvicorn backend.main:app --reload --port 8000`  
Frontend: `cd frontend`  
`npm run dev`







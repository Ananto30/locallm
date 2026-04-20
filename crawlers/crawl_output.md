[ ](https://www.reddit.com/r/ollama/)
[r/ollama](https://www.reddit.com/r/ollama/)
• 2y ago
[AI_ML_preneur](https://www.reddit.com/user/AI_ML_preneur/)
#  What is the best LLM to run function calling in Ollama? 
I have Nvidia 3090 (24gb vRAM) on my PC and I want to implement function calling with ollama as building applications with ollama is easier when using Langchain. 
I have tried llama3-8b and phi3-3.8b for using function calling. Their performance is not great. Llama3-8b is good but often mixes up with multiple tool calls. 
I have also tried nous Hermes’ llama3-8b (full model 16gb) however when running it through ollama function calling is not supported. Is there a resource for this someone can help me with? 
Is there a fine tuned LLM model with good instructions on how to implement function calling with ollama available. 
Any help will be appreciated and TIA. 
Share 
[ ClickUp_App](https://www.reddit.com/user/ClickUp_App/)
• [ Promoted ](https://www.reddit.com/user/ClickUp_App/)
What if AI ran the busywork?
View More
clickup.com 
[ u/odidonederland](https://www.reddit.com/user/odidonederland/)
• [ Promoted ](https://www.reddit.com/user/odidonederland/)
iPhone 17 bij Odido.
Shop Now
www.odido.nl 
[ u/Arcady2026](https://www.reddit.com/user/Arcady2026/)
• [ Promoted ](https://www.reddit.com/user/Arcady2026/)
Wanneer heb je voor het laatst iets gebouwd waar je écht trots op was?
Apply Now
werkenbij.arcady.nl 
Sort by: 
Best
Open comment sort options
* Best
* Top
* New
* Controversial
* Old
* Q&A
[ ](https://www.reddit.com/user/Paulonemillionand3/)
[ Paulonemillionand3 ](https://www.reddit.com/user/Paulonemillionand3/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xmlyw/)
<https://docs.mistral.ai/capabilities/function_calling/> no need for langchain so far, for me. 
Reply  Share 
[ ](https://www.reddit.com/user/nic_key/)
[ nic_key ](https://www.reddit.com/user/nic_key/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7x5vd2/)
I also did not test this one yet, but it also looks promising 
<https://huggingface.co/NousResearch/Hermes-2-Theta-Llama-3-8B-GGUF>
[ ](https://www.reddit.com/user/Ska82/)
[ Ska82 ](https://www.reddit.com/user/Ska82/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7z0kan/)
i have. It is pretty decent. The problem is Ollama doesnt allow any other roles other than user, system and assistant while Nous's Hermes 2 model was finetuned on another role called <tool>. So you have to wrangle a little bit with it using the user role. but otherwise pretty good. They have also provided a function calling repo: <https://github.com/NousResearch/Hermes-Function-Calling> which uses this <tool> tag. I tried using this model on llama cpp and it works well 
[ ](https://www.reddit.com/user/nic_key/)
[ nic_key ](https://www.reddit.com/user/nic_key/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7zflx5/)
Nice, great to hear! Did you make use of the function calling prompt format when using Theta Llama? 
<https://huggingface.co/NousResearch/Hermes-2-Theta-Llama-3-8B-GGUF#prompt-format-for-function-calling>
2 more replies 
2 more replies 
[ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7zflx5/?force-legacy-sct=1) [ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7z0kan/?force-legacy-sct=1) [ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7x5vd2/?force-legacy-sct=1)
[ ](https://www.reddit.com/user/ggone20/)
[ ggone20 ](https://www.reddit.com/user/ggone20/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l820393/)
Llama 3 8B is the best hands down. I didn’t read any of the comments below but I have extensive experience and testing function calling from local LLMs. Un-finetuned. Just the vanilla version from Meta. It’s the only small model that consistently gets things right. Everything else is worse than hot garbage. 
[ ](https://www.reddit.com/user/sergeant113/)
[ sergeant113 ](https://www.reddit.com/user/sergeant113/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l820cxh/)
Would you mind sharing your prompt template for function calling? I’m having trouble with Llama-3 8B adhering consistently to function call when using openai function call template. 
[ ](https://www.reddit.com/user/ggone20/)
[ ggone20 ](https://www.reddit.com/user/ggone20/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l820kb3/)
I went down and read a few comments - anyone recommending a fine-tune without trying it themselves is mistake. Llama3 doesn’t seem to fine-tune well since nobody has a quality enough dataset to make it any better than what Meta has already done. 
That said, prompting, multi-shot prompting, checking response recursively - you can get other models to work somewhat… just use llama 3. Use together.ai for inference and its $0.90/million tokens in/out. 
[ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l820393/?force-legacy-sct=1)
[ ](https://www.reddit.com/user/fasti-au/)
[ fasti-au ](https://www.reddit.com/user/fasti-au/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l88wg90/)
Qwen2 is looking very good to my setup. Crewai and various llm personalities 
[ u/odidonederland](https://www.reddit.com/user/odidonederland/)
• [ Promoted ](https://www.reddit.com/user/odidonederland/)
iPhone 17 bij Odido.
Shop Now
www.odido.nl 
[ ](https://www.reddit.com/user/AI_ML_preneur/)
[ AI_ML_preneur ](https://www.reddit.com/user/AI_ML_preneur/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7wsrcs/)
Update: <https://ollama.com/joefamous/firefunction-v1>
Haven’t tested it yet but the demo page looks promising 
[ ](https://www.reddit.com/user/Unlucky-Message8866/)
[ Unlucky-Message8866 ](https://www.reddit.com/user/Unlucky-Message8866/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l8102mc/)
old stuff, the newer mistral or hermes are superior 
[ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7wsrcs/?force-legacy-sct=1)
[ ](https://www.reddit.com/user/Past-Grapefruit488/)
[ Past-Grapefruit488 ](https://www.reddit.com/user/Past-Grapefruit488/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xns64/)
This is not any issue with models. You need to customize the prompts in Langchain for Phi-3 / Llama-3. Langchain uses OpenAI prompts by default and these do not work with other models. For example, model might not be able to identify how to use name of function and parameters of function. 
Either change the parsers to understand Model's output or change the Prompt to match OpenAI's output. 
[ ](https://www.reddit.com/user/sergeant113/)
[ sergeant113 ](https://www.reddit.com/user/sergeant113/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xtvma/)
Modify how? What’s the best prompt format for llama-3 8B function calling? Llama-3 70B is pretty good with just openai func-call format, but its smaller cousin isn’t. 
[ ](https://www.reddit.com/user/Past-Grapefruit488/)
[ Past-Grapefruit488 ](https://www.reddit.com/user/Past-Grapefruit488/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xv1b2/)
Assign a new value to prompt.template (For the chain or agent). You can print current value to inspect. 
5 more replies 
5 more replies 
[ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xv1b2/?force-legacy-sct=1) [ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xtvma/?force-legacy-sct=1)
[ ](https://www.reddit.com/user/joey2scoops/)
[ joey2scoops ](https://www.reddit.com/user/joey2scoops/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7ybji7/)
Maybe this might help 🤷‍♂️ 
<https://youtu.be/0ou51l-MLCo?si=_ZggcCRHdMGELOTp>
[ More replies  ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7xns64/?force-legacy-sct=1)
[ u/Arcady2026](https://www.reddit.com/user/Arcady2026/)
• [ Promoted ](https://www.reddit.com/user/Arcady2026/)
Wanneer heb je voor het laatst iets gebouwd waar je écht trots op was?
Apply Now
werkenbij.arcady.nl 
[ ](https://www.reddit.com/user/topherness54/)
[ topherness54 ](https://www.reddit.com/user/topherness54/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7zvjln/)
Have you tried codellama model? 
[ ](https://www.reddit.com/user/raj__1990/)
[ raj__1990 ](https://www.reddit.com/user/raj__1990/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l8a6xos/)
Llama3 and mistral:v0.3 
You can try out in this extension for free 
<https://marketplace.visualstudio.com/items?itemName=nr-codetools.agentsmith>
[ ](https://www.reddit.com/user/grudev/)
[ grudev ](https://www.reddit.com/user/grudev/)
false • [ 2y ago ](https://www.reddit.com/r/ollama/comments/1dcbivu/comment/l7y0bxd/)
> as building applications with ollama is easier when using Langchain 
Respectfully disagree, and the issues you are experiencing are evidence that that's not quite true. 
## 
View Post in 
[Português (Brasil) ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=pt-br)
[日本語 ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=ja)
[繁體中文 ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=zh-hant)
[简体中文 ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=zh-hans)
See more  See fewer 
[Türkçe ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=tr)
[Українська ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=uk)
[Norsk (Bokmål) ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=no)
[Čeština ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=cs)
[Dansk ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=da)
[한국어 ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=ko)
[Srpski ](https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/?tl=sr)
##  Top Posts 
  * [ Reddit  reReddit: Top posts of June 10, 2024
* * * ](https://www.reddit.com/posts/2024/june-10-1/global/)
  * [ Reddit  reReddit: Top posts of June 2024
* * * ](https://www.reddit.com/posts/2024/june/global/)
  * [ Reddit  reReddit: Top posts of 2024
* * * ](https://www.reddit.com/posts/2024/global/)


[Reddit Rules](https://www.redditinc.com/policies/content-policy) [Privacy Policy](https://www.reddit.com/policies/privacy-policy) [User Agreement](https://www.redditinc.com/policies/user-agreement) [Accessibility](https://support.reddithelp.com/hc/sections/38303584022676-Accessibility) [Reddit, Inc. © 2026. All rights reserved.](https://redditinc.com)
Let us know your cookie preferences 
Review your cookie preferences 
Reddit uses cookies and similar technologies to:
  * Keep the website operational and running properly
  * Prevent fraud and abuse
  * Monitor site usage and performance metrics


If you choose “Accept All” we’ll also use cookies to:
  * Personalize your recommendations and ads
  * Measure the performance of ads
  * Develop and improve new features and services


If you choose “Reject Optional Cookies” we won’t use cookies for these additional uses. You can update your cookie preference from your settings.
Learn more about [how Reddit uses cookies](https://www.reddit.com/en-us/policies/cookies).
Accept All  Reject Optional Cookies 

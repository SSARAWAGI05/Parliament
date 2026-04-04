import os
import sys
import json
sys.path.append("/Volumes/SARAWAGI/Projects/SingleAgentDebate/Modular_Copy")

from judge.judge import judge_debate

def test():
    print("Running judge test...")
    transcript = """
Turn 1 — AFF-1 (AFFIRMATIVE)
Honourable judges, esteemed opponents, and fellow debaters, I stand before you today to defend the proposition that Universal Basic Income should be implemented globally. As an education policy analyst, I firmly believe that UBI is the key to unlocking a more equitable and prosperous society.

Firstly, let us address the notion that UBI will lead to laziness and dependency. On the contrary, numerous pilot programs have shown that UBI can actually increase motivation and productivity. For instance, the Circles UBi currency pilot in Berlin found that participants reported feeling more secure and empowered, leading to increased engagement in community activities and entrepreneurship. [PAPER-I]

Furthermore, UBI provides an essential safety net for the most vulnerable members of our society. According to Wikipedia, a universal basic income ensures that every individual has access to a minimum standard of living, regardless of their employment status. [WIK-1] This is particularly crucial for those struggling with poverty, disability, or chronic illness, who often face significant barriers to accessing healthcare and education.

Moreover, UBI has the potential to reduce poverty and income inequality. As explained in Web-1, UBI pilots have demonstrated a reduction in financial stress and increased sense of security, leading to improved overall well-being. [WEB-3]

It is also important to note that UBI does not necessarily require a complete overhaul of our current economic systems. Rather, it can be implemented alongside existing social welfare programs, ensuring a gradual transition to a more equitable distribution of wealth.

In conclusion, honourable judges, I urge you to recognize the transformative potential of Universal BasicIncome. By providing every individual with a safety net, empowering marginalized communities, and reducing poverty and inequality, UBI offers a beacon of hope for a brighter, more just future. Let us seize this opportunity to create a world where everyone has the chance to thrive. Thank you.

Turn 2 — NEG-1 (NEGATIVE)
Honourable Judges, esteemed opponents and fellow debators, I rise to challenge the proposition that universal basic income should be implemented worldwide. As a child psychologist focused on development, I am compelled to scrutinize the notion that a blanket guarantee of income would be a panacea for societal ills.

While my opponent touted the success of the Circules UBI currency pilote, I must highlight the limitations of this study. Firstly, the sample size was alarmingly small, comprising merely twenty-five individuals. Secondly, the findings were based on self-reported data, which is inherently susceptible to bias. Furthermore, the study failed to control for confounding variables, such as pre-existing socioeconomic conditions, that could have influenced the outcomes.

My opponent also cited Wikipedia's definition of universal basic income, emphasizing its role in providing a safety net. However, I contend that this oversimplifies the complexities of poverty and vulnerability. A one-size-fits-all approach neglects the diverse experiences of individuals and communities, many of whom require tailored support rather than a generic handout.

Regarding the supposed reduction in poverty and income inequity, I must point out that the evidence presented was anecdotal and lacked concrete data. Moreover, the notion that universal basic-income would magically eradicate poverty and inequality is overly optimistic. In reality, addressing these issues requires a multifaceted approach, incorporating education, job creation, and targeted social programs.

As a society, we must prioritize human dignity over simplistic solutions. By recognizing the intricate web of factors contributing to poverty and inequality – including systemic injustices, lack of opportunities, and structural barriers – we can develop more effective strategies for uplifting marginalized communities.

In conclusion Honourable Judges, while the idea of universal basic-income may seem appealing, it is crucial to critically evaluate the evidence and consider the potential consequences. By prioritizing human density over economic efficiency we can create societies where everyone has an equal chance to thrive not just survive.

Turn 3 — AFF-2 (AFFIRMATIVE)
Honourable judges, esteemed opponents, and fellow debaters, I stand before you today to defend the notion that Universal Basic Income should be implemented globally. As a cognitive scientist studying learning efficiency, I firmly believe that UBI is not only a necessary step towards reducing poverty and income inequality but also a crucial investment in humanity's collective well-being.

Firstly, let us address the concerns raised by my opponent regarding the limitations of pilot programs. While it is true that the Circles Ubi pilot study had a small sample sizes and biased selfreported data, we cannot dismiss the findings entirely. In fact, the study showed that participants reported higher levels motivation and security after receiving UBI, which is a significant indicator of its effectiveness. Moreover, the study highlights the importance of community engagement and social connections in promoting well-being, which is often overlooked in traditional economic models.

Furthermore, UBI provides an unparalleled safety net for the most vulnerable populations, including the elderly, children, and those living in poverty. By providing a basic income, we ensure that everyone has access to the necessities of life, regardless of their employment status. This is particularly crucial in times of economic uncertainty, where job insecurity and unemployment rates are on the rise.

In addition, UBI can be implemented alongside existing social programmes, allowing for a gradual transition to a more equitable society. It is essential to recognize that UBI should not replace existing social services but rather complement them, ensuring that everyone receives the support they need to thrive.

My opponent argued that a one-sizedfits-all approach neglects the diverse experiences and Needs of different communities. I agree that every individual has unique circumstances, and UBI should be tailored to address these differences. However, I propose that UBI can serve as a foundation upon which more targeted interventions can be built, addressing specific needs and vulnerabilities.

In conclusion, honourable judges, I urge you to consider the overwhelming evidence supporting the implementation of Universal Basic Income. By prioritizing human dignity over mere economic efficiency, we can create a more just and compassionate society. Let us recognize that UBT is not a panacea but a vital step towards a brighter future for all. Thank you.

Turn 4 — NEG-2 (NEGATIVE)
Honourable chair, esteemed judges, and fellow debaters, I rise today to oppose the notion that Universal Basic Income should be implemented globally. As a veteran classroom teacher, I have witnessed firsthand the complexities of poverty and its multifaceted nature. Implementing a one-size-fits-all solution like UBI would oversimplify the issue and fail to account for the unique experiences of individuals and communities.

While proponents of UBI often cite the Circles Ubi pilot program as evidence of its effectiveness, I must respectfully disagree. The limited sample size of this study and the biased self-reported nature of the data render its conclusions unreliable. Furthermore, the pilot's focus on a specific community and context cannot be extrapolated to the global scale.

According to [WIKIPEDIA-1], Universal Basic Income is a social experiment that provides a minimum income to every citizen, regardless of employment status. This concept is fundamentally flawed, as it fails to acknowledge the diverse needs and circumstances of individuals worldwide. A blanket solution like UBi would neglect the complex interplay of factors contributing to poverty and income disparity.

Moreover, proponents of UBi often tout its potential to increase motivation and productivity. However, I argue that this assumption is based on a simplistic view of human nature. People are driven by a range of factors beyond mere financial incentives. As [PAPER-I] reveals, the Circles UbI pilot participants' increased motivation was largely due to their identification with community values and ideals, rather than the monetary reward itself.

In reality, implementing UBi would likely lead to unintended consequences, such as decreased workforce participation and reduced innovation. By providing a safety net without strings attached, we risk creating a culture of dependency rather than empowering individuals to take control of their lives.

Instead of relying on a single, sweeping solution like UBl, we should adopt a nuanced approach that acknowledges the diversity of human experience. We must recognize that poverty and income disparities require targeted interventions, tailored to the unique contexts and needs of different communities.

In conclusion, honourable chair, I urge you to reject the notion that UBi is a panacea for global poverty and inequality issues. Rather, let us strive for a more thoughtful, contextualized approach that prioritizes the dignity and agency of individuals, rather than simply throwing money at the problem. Thank you.

Turn 5 — AFF-1 (AFFIRMATIVE)
Honourable judges, esteemed opponents, and fellow debaters, today we gather to discuss a pressing issue that affects us all: the implementation of Universal Basic Income (UBI). As the affirmative team, we firmly believe that UBI is the solution to eradicate poverty, promote economic stability, and foster a more equitable world.

Firstly, let me address the notion that UBI neglects the complexity of poverty and ignores the diverse needs of communities. While it is true that poverty is a multifaceted problem, UBI is designed to provide a fundamental safety net for all individuals, regardless of background or circumstances. By doing so, it addresses the most basic human need – the right to survive. As stated in Wikipedia, "A UBi would receive independently from any income" [WIK-1]. This means that UBI would not replace existing social programs, but rather complement them, ensuring a gradual transition towards a more equitable societal structure.

Furthermore, proponents of UBI often argue that it would lead to a culture of dependency and decreased workforce participation. However, the Circles UBCurrency pilot program in Germany demonstrated that participants reported higher levels motivation and security after receiving UBI [PAPER-I]. This suggests that UBI can actually stimulate entrepreneurial spirit and encourage individuals to pursue their passions, rather than relying solely on government assistance.

Moreover, UBI has the potential to bridge the widening wealth gap between nations. As the world becomes increasingly interconnected, it is crucial that we address the disparities in income distribution. Implementing UBI globally would ensure that every individual has access to a basic standard of living, regardless of geographical location or socio-economic status.

In conclusion, honourable judges, while critics may argue that U BI is a simplistic solution, we believe that it is a vital step towards creating a more just and equitable society. By providing a safety net, promoting motivation and security, and bridging the wealth gap, UBI can help us build a brighter, more prosperous future for all. Let us seize this opportunity to redefine our understanding of economic stability and social justice.

Turn 6 — NEG-1 (NEGATIVE)
Honourable chair, esteemed judges, and fellow debaters,

As a child psychologist focused on development, I am compelled to express my deep reservations regarding the notion of implementing Universal Basic Income (UBI). While proponents of UBi tout its potential to alleviate poverty, I firmly believe that this simplistic solution oversimplifies the complexities of human experience and neglects individual differences.

Firstly, UBI is hardly a novel concept. As Wikipedia defines it, UBI "is a social welfare policy in which all citizens or residents of a country receive a regular and unconditional sum ofmoney from the government." This concept is merely a rebrand of existing socialwelfare policies, which have consistently failed to address the rootcauses of poverty.

Furthermore, the CirclesUBICurrency pilot, touted as a success story, suffers from significantmethodological flaws. With a small sample sizethat raises concerns about generalizable findings, we cannot extrapolate itsresults to the broader population. Moreover, the study relied heavily onself-reported data, which is inherently subjective and prone to bias.

In addition, proponents of UBlittle attention to the fundamental causes ofpoverty, such as access toreducation, healthcare, employment opportunities, and social support networks. By focusing solely on providing a basic income, we risk overlooking the intricate web of factors that contribute to poverty.

Rather than relying on anecdotalevidence from isolated pilots, we should examine the broader critiques of UBI. For instance, existing social programs aimed at alleviating poverty have often failed to achieve their intended outcomes. We must learn from these failures and develop a more nuanced understanding of the complexities surrounding poverty.

In conclusion, while the idea of UBI may seem appealing, it is crucial that we critically evaluate its limitations and unintended consequences. Implementing UBI without considering the complexities of poverty and human experience would be a misguided attempt to solve a multifaceted problem with a simplistic solution. Instead, let us prioritize addressing the rootcausess of poverty and promoting sustained economic growth.

Thank you.

Turn 7 — AFF-2 (AFFIRMATIVE)
Honourable judges, esteemed opponents, and fellow debaters, I rise today to defend the notion that Universal Basic Income should be implemented globally. As a cognitive scientist studying learning efficiency, I firmly believe that UBI is not only a necessary step towards eradicating poverty but also a crucial component in promoting economic stability and individual well-being.

Firstly, let us examine the Circles UBCurrency pilot program. This innovative initiative demonstrated that participants reported higher levels and motivation after receiving UBI. This finding is significant because it highlights the potential of UBI to boost morale and confidence among individuals. Moreover, UBI provides individuals with a sense of security, allowing them to take risks and pursue their passions without worrying about financial instability. As [PAPER-I] shows, participants in the pilot reported higher levels motivation after being granted access to money via their digital wallets.

Furthermore, UBI offers a fundamental safety net for every individual, regardless of their employment status. It is a vital component in addressing poverty and income equality. By providing a basic income, governments can ensure that everyone has access to the necessities of life, thereby reducing the likelihood of poverty and its associated problems. As [WEB-3], Universal Basic Income has moved from academic theories to mainstream policy debates, and it is essential that we consider its potential impact on our societies.

Some critics argue that UBi oversimplifies the issue of poverty and neglect individual differences. However, I counter that UBI acknowledges the complexity of poverty by recognizing that it is not solely caused by individual failures but rather by structural issues such as lack access to education and employment opportunities.

In conclusion, honourable judges, I urge you to recognize the significance of Universal BasicIncome in promoting economic and individual well-beings. By providing every individual with a basic income guarantee, we can create a more equitable society where everyone has the opportunity to thrive. Let us seize this chance to revolutionize the way we think about poverty and prosperity, and let us make Universal Basic Income a reality. Thank you.

Turn 8 — NEG-2 (NEGATIVE)
Honourable chair, esteemed judges, fellow debaters, and guests, I rise today to oppose the notion that Universal Basic Income should be implemented globally. As a veteran classroom teacher, I've witnessed firsthand the complexities of poverty and the inadequacies of simplistic solutions.

The previous speaker touted the CircLES piloting as a success story, citing increased motivation and security among participants. However, I'd like to highlight the methodological flaws in this study. With a small sample size and limited generalizability, can we truly extrapolate these findings to the entire global population? Moreover, didn't the same study also reveal that participants' motivations were deeply rooted in their identification with community values rather than the UBI itself?

Furthermore, proponents of UBI often ignore the root causes poverty, such us lack of access education, healthcare and employment opportunities, as stated in [WEB-4]. Instead, they propose a blanket solution that oversimplifies the issue and neglects individual differences. This approach is reminiscent of the failed social programs of the past, which have left many communities worse off.

According to [WIKIPedia], UBI is defined as a social welfare policy where all members receive a regular unconditional sum of government money. But doesn't this definition gloss over the very real concerns about the impact on labor markets and the potential for dependency on government handouts?

In reality, UBI is not a panacea for poverty. It's a Band-Aid solution that distracts us from the real issues. We need to focus on addressing the systemic problems that perpetuate poverty, rather than throwing money at the symptoms.

As [PAPER-I] reveals, even blockchain-based UBI pilots like CircLES have limitations. We cannot rely solely on anecdotal stories or small-scale experiments to inform our policy decisions. We need rigorous research and evidence-based solutions.

In conclusion, honourable chair, while the idea of UBI might seem appealing, it is a flawed and oversimplified approach to addressing poverty. We must prioritize nuanced solutions that tackle the root causes, rather than relying on quick fixes. Thank you.
"""
    epistemic_data = {
        "aff_supported": 3,
        "aff_contradicted": 2,
        "aff_mixed": 1,
        "aff_unverifiable": 1,
        "neg_supported": 2,
        "neg_contradicted": 1,
        "neg_mixed": 0,
        "neg_unverifiable": 1,
    }

    try:
        result = judge_debate(
            "Universal Basic Income should be implemented globally",
            transcript,
            epistemic_data
        )
        
        output_file = "outputs/debates/judge_report_ubi_manual.txt"
        with open(output_file, "w") as f:
            f.write(result["formatted"])
        
        print("\n=== FORMATTED VERDICT ===")
        print(result["formatted"])
        
        print(f"\n✅ Test completed successfully. Report saved to {output_file}")
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test()

/**
 * Community research survey creator for r/phinvest.
 * Run createCommunityInvestingSurvey() once from Google Apps Script.
 * The script creates the form and logs both the edit URL and respondent URL.
 */
function createCommunityInvestingSurvey() {
  var form = FormApp.create('Help Us Understand Filipino Investors');
  form.setDescription(
    'Let’s build a clearer picture of what Filipino retail investors follow, discuss, and need. This short, community-based survey takes about 3 minutes.\n\n' +
    'Please do not share account details, portfolio screenshots, exact portfolio values, or other sensitive financial information. Responses are anonymous unless you voluntarily provide contact details at the end.'
  );
  form.setConfirmationMessage('Salamat for contributing to the community! Your response has been recorded.');
  form.setProgressBar(true);

  form.addSectionHeaderItem()
    .setTitle('What to expect')
    .setHelpText('This survey has a few short sections about the investments you follow and how you find information. It should take about 3 minutes. You may skip any optional question.');
  form.addSectionHeaderItem().setTitle('A quick privacy note');
  form.addSectionHeaderItem()
    .setTitle('Please read before continuing')
    .setHelpText(
      'To support the safe and transparent use of your information, please read and understand the provisions below. This consent notice is based on Republic Act No. 10173, also known as the Philippine Data Privacy Act of 2012, and its Implementing Rules and Regulations.\n\n' +
      'CONSENT DECLARATION\n\n' +
      'By voluntarily answering this survey, you authorize the survey organizers to collect, store, and process your responses solely for community research concerning the investment interests, research habits, and information needs of Filipino retail investors.\n\n' +
      '1. Use of information\nYour responses may be used for aggregated statistical analysis, interpretation, and reporting related to this community research. We will not intentionally publish your name, contact details, or other personally identifiable information. Please do not submit sensitive financial information.\n\n' +
      '2. Access and confidentiality\nAccess to collected responses will be limited to the survey organizers and authorized members of the research team. Information will not be sold or shared with third parties for unrelated purposes, except where disclosure is required by law.\n\n' +
      '3. Data retention\nResponses will be retained only for as long as reasonably necessary to complete the research, analyze the findings, and prepare any summary report. Data will then be securely deleted or anonymized where practicable.\n\n' +
      '4. Data security\nReasonable physical, electronic, and administrative safeguards will be used to protect responses from loss, unauthorized access, alteration, or disclosure.\n\n' +
      '5. Voluntary participation and withdrawal\nParticipation is voluntary. You may stop answering at any time before submitting the form. If you provide contact details, you may request that they be removed by contacting the survey organizers.\n\n' +
      '6. Questions and concerns\nFor questions about this survey or the handling of responses, please contact the survey organizers through the contact information provided in the survey post.'
    );
  form.addCheckboxItem()
    .setTitle('Do you consent to participate?')
    .setChoiceValues(['Yes, I have read the privacy notice and consent to the collection and processing of my responses for this community research.'])
    .setRequired(true);

  form.addPageBreakItem().setTitle('A little about you');
  form.addMultipleChoiceItem()
    .setTitle('How long have you been investing?')
    .setChoiceValues(['Less than 1 year', '1–3 years', '4–7 years', 'More than 7 years', 'I am still learning and have not invested yet'])
    .setRequired(true);
  form.addCheckboxItem()
    .setTitle('Which markets or investments do you follow?')
    .setChoiceValues(['Philippine stocks', 'US stocks', 'Other global stocks', 'ETFs', 'REITs', 'Mutual funds', 'Index funds', 'Bonds', 'Cryptocurrency', 'I do not currently invest but follow financial markets'])
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('How often do you research investments?')
    .setChoiceValues(['Daily', 'Several times per week', 'Weekly', 'Monthly', 'Only when considering an investment', 'Rarely'])
    .setRequired(true);

  form.addPageBreakItem().setTitle('What does the community follow?');
  form.addParagraphTextItem()
    .setTitle('Which Philippine stocks do you follow?')
    .setHelpText('Enter names or ticker symbols, separated by commas. Leave blank if none.')
    .setRequired(false);
  form.addParagraphTextItem()
    .setTitle('Which US or international stocks do you follow?')
    .setHelpText('Enter names or ticker symbols, separated by commas. Leave blank if none.')
    .setRequired(false);
  form.addParagraphTextItem()
    .setTitle('Which indices or ETFs do you follow?')
    .setHelpText('Enter names or tickers, separated by commas. Leave blank if none.')
    .setRequired(false);
  form.addParagraphTextItem()
    .setTitle('Which five investments matter most to you?')
    .setHelpText('List stocks, indices, ETFs, REITs, funds, or other investments.')
    .setRequired(true);
  form.addCheckboxItem()
    .setTitle('Why do you follow them?')
    .setChoiceValues(['I currently own them', 'I am considering buying them', 'I am considering selling them', 'I follow them for long-term investing', 'I follow them for dividends or income', 'I follow them for short-term trading', 'I compare them with other investments', 'I follow them for education or general interest', 'Other'])
    .setRequired(true);

  form.addPageBreakItem().setTitle('Your research habits');
  form.addCheckboxItem()
    .setTitle('Where do you get investment information?')
    .setChoiceValues(['Company annual reports or investor-relations pages', 'Broker research', 'TradingView', 'Yahoo Finance', 'Google Finance', 'Investing.com', 'Seeking Alpha', 'Financial news websites', 'YouTube', 'Reddit or other online communities', 'Facebook groups or Messenger groups', 'Google Sheets or Excel', 'Advice from friends or family', 'Other'])
    .setRequired(true);
  form.addCheckboxItem()
    .setTitle('What do you look for when researching an investment?')
    .setChoiceValues(['Price and price history', 'Company financial statements', 'Revenue and earnings growth', 'Dividends', 'Debt and cash position', 'Valuation ratios', 'Analyst opinions or price targets', 'Industry and competitor information', 'News and company announcements', 'Economic or market conditions', 'Investor discussions and opinions', 'Other'])
    .setRequired(true);
  form.addParagraphTextItem()
    .setTitle('What is hardest about investment research?')
    .setRequired(false);
  form.addCheckboxItem()
    .setTitle('What would make investment research easier for Filipino retail investors?')
    .setChoiceValues(['Simpler explanations', 'More reliable Philippine-market data', 'More beginner-friendly education', 'Better comparisons between investments', 'More transparent information sources', 'Easier access to company financials', 'Less expensive research tools', 'More community discussion and shared knowledge', 'Better mobile access', 'Other'])
    .setRequired(true);
  form.addParagraphTextItem()
    .setTitle('What else should this community explore?')
    .setRequired(false);

  form.addPageBreakItem().setTitle('Optional follow-up');
  form.addMultipleChoiceItem()
    .setTitle('Would you like to see a summary of the findings?')
    .setChoiceValues(['Yes', 'Maybe', 'No'])
    .setRequired(true);
  form.addTextItem()
    .setTitle('Email address or Reddit username (optional)')
    .setHelpText('Provide this only if you would like to receive the community findings. This is optional.')
    .setRequired(false);

  Logger.log('Edit URL: ' + form.getEditUrl());
  Logger.log('Respondent URL: ' + form.getPublishedUrl());
}

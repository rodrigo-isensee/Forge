---
tipo: review
contrato: 1
pedido: release-0.51.4
branch: melhoria/release-0.51.4
commit: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: leva da 0.51.4 contra a main (release-0.51.4 E2.1)

Julga o conjunto dos 83 PRs, de origin/main (1d73657150a7acd00ebb8d63949c1ccd9116f353) até o `commit:`: como eles se juntam, a marca, o CHANGELOG, o corpo do PR 2083 e o que a catraca acusa. Cada PR já tem parecer próprio. O que não foi lido está no fim.

## Achados
- A1 (recomendado) stacks/python/pronto.md:11 · O CHANGELOG (linha 43) diz "logo depois da linha `rapido`"; este arquivo e o de `stacks/node-react` dizem só "em outra linha". A posição importa: no fim do `pre-push.local` o comando pode não rodar. Dizer a posição nos dois, em PR seguinte.
- A2 (recomendado) CHANGELOG.md:9 · A entrada do `arquivar-historico --provas` não diz que ele só se usa com todas as sessões já na 0.51.4: a versão anterior não acha a prova movida. O corpo do PR diz. Levar o aviso ao PR da main e à release.

## Parecer
Aprovado. Nenhum bloqueante: não achei, no conjunto, nada que quebre quem atualiza, perca dado ou abra furo explorável.

Duas perguntas ao dono seguem em aberto, e este parecer não as dá por respondidas:
- **Exceção à `R-QA` (#2058):** a marca não depende dela, porque contra a develop a catraca passa. A promoção para a homolog e o PR da main dependem.
- **Modelo de CI dos projetos (#2021):** falta o dono confirmar que a junção não repete a suíte. Se ele disser não, o #2021 é revertido antes da promoção, e a marca, o CHANGELOG e este parecer são refeitos no que ele toca.

### Como os PRs se juntam
- **Provas arquivadas (#2013, #2024, #2025, #2051, #2078):** os leitores, o hook que guarda a parte arquivada e a ferramenta que a escreve entram juntos. O período em que a parte era lida sem a guarda acabou com o #2025.
- **Leitura do `origin` (#2005, #2022, #2026, #2039, #2065):** sem resposta do servidor, a leitura recusa; atrás de proxy do ambiente, volta a responder. A leitura local roda com configuração vazia, e a lista do que é parecer é uma só.
- **Junção automática (#2034, #2042, #2050, #2056, #2075):** nasce desligada, só o dono a liga, e ela para quando não lê os checks exigidos. As conferências da trava (#2053, #2068, #2071, #2073) são relidas antes do merge.
- **Contador da versão (#2012, #2019, #2020):** ferramenta, status e textos usam a mesma unidade, cartões entregues. Não achei "20 itens" de versão sobrando em agentes, skills, regras ou modelos.
- **CI (#2015, #2047, #2079):** o envio só de parecer não repete a suíte do mesmo conteúdo; o Python 3.14 roda a cada merge, fora da espera do merge seguinte.
- **Fluxo do autor (#2028, #2033, #2037, #2058):** brief, skills e agentes dizem o mesmo: rascunho no primeiro commit e só o teste do item na máquina. A conferência da entrega e a junção seguem exigindo o CI verde.
- **Selo do resultado (#2043):** cobre os módulos `forge_check_*`, inclusive os que nasceram no #2029 e no #2051.
- **Catraca (#2011, #2023, #2038, #2055, #2057, #2061, #2081):** os sete se somam; só o #2011 e o #2038 aceitam algo que antes era recusado.
- **Cópias (#2010, #2030, #2049):** a criação interrompida se desfaz só no que ela criou, e a limpeza nova segura a cópia sempre que a leitura falha.

### Marca e CHANGELOG
- Contra a develop (e55f36e811ddee19a3667a4af56e00970cc1d129) mudam só o `CHANGELOG.md`, as duas `plugin.json`, `tests/pesos-d4.json` e os 83 fragmentos apagados. Nenhum código de produto.
- São 83 PRs, 83 fragmentos e 97 entradas. Comparado por script, 84 entradas são iguais ao fragmento e 13 têm o texto acertado, as que o corpo lista. Os acertos previstos na seção 2.2 do roteiro estão todos feitos.
- O #2052 tem duas entradas, com etapas diferentes: a dos pesos é da E900.1478 e a das anotações, da E900.1489. A segunda está certa: é a etapa do commit que fez esse conserto.

### Corpo do PR 2083
- Os 83 PRs do corpo são os 83 merges desde a marca da 0.51.3. Os 49 com rótulo no GitHub são os 49 da tabela.
- As 4220 linhas do `teto:` incluem `.github/`, que a frase não cita: são 4105 em `bin/`, `hooks/`, `scripts/` e `tests/catraca.py`, mais 115 em `.github/`. Acertar a frase no PR da main.

## Regras afrouxadas da versão
- afrouxamento real: sim. 15 dos 83 PRs passam a aceitar algo que antes era recusado ou repetido, segundo ao menos um dos pareceres deles. Nenhum libera junção sem CI verde e pareceres, e a leitura do conjunto não achou outro.

As decisões são as que o roteiro da release aponta.

| PR | O que passa a ser aceito | Decisão que cobre |
|---|---|---|
| #2009 | Endereço do repositório com e sem `.git` no fim conta como o mesmo no registro de autoria | dono, 30/12 07:55 |
| #2011 | A catraca lê o texto do PR como a página o mostra; duas formas visíveis deixam de ser recusadas | dono, 30/12 14:54 |
| #2013 | O leitor aceita a prova da parte arquivada; encerrado pela guarda do #2025 | dono, 29/12 18:00 e 30/12 14:53 |
| #2015 | O envio só de parecer não repete a suíte que o mesmo conteúdo já passou | dono, 30/12 11:51 e 14:54 |
| #2021 | No modelo de CI dos projetos, a junção não repete a suíte já verde no PR | dono, 30/12 11:51, só indireta: **em aberto**; sem rótulo |
| #2024 | O mesmo do #2013, nos outros leitores; encerrado pelo #2025 | dono, 29/12 18:00 e 30/12 14:54 |
| #2027 | Três recusas da ferramenta de mutação que não eram falha de teste deixam de reprovar | dono, 30/12 15:24, item 1 |
| #2028 | No Forge, o autor entrega sem esperar o CI; conferência e junção exigem o verde | dono, 30/12 15:24, item 2 |
| #2034 | A junção automática existe, desligada; só o QA a conta, e só com ela ligada | dono, 30/12 15:24, item 4; sem rótulo |
| #2038 | O teste só renomeado, com o corpo igual, não conta como apagado | dono, 30/12 15:24, item 7c |
| #2040 | O teste do orçamento de 1 MB conta só o tempo de processador; só o QA o conta | dono, 30/12 15:24, item 13; sem rótulo |
| #2045 | A conferência prévia do nome do teste aceita alguns nomes que recusava | dono, 31/12 12:04 |
| #2049 | A limpeza tira a cópia cujo commit local está inteiro num commit do servidor | dono, 30/12 15:24, item 5 |
| #2058 | O autor roda na máquina só o teste do próprio item; o resto fica com o CI do PR | dono, 31/12 10:44; a exceção à `R-QA` está **em aberto** |
| #2078 | A prova antiga pode sair do pedido, só pela ferramenta, para uma parte guardada | dono, 29/12 18:00 |

**Com rótulo e sem afrouxar (37):** #1999, #2000, #2002, #2005, #2006, #2007, #2016, #2018, #2020, #2022, #2023, #2025, #2026, #2029, #2031, #2032, #2035, #2037, #2039, #2043, #2044, #2047, #2051, #2054, #2055, #2056, #2057, #2059, #2061, #2062, #2065, #2067, #2069, #2076, #2077, #2079 e #2081. O motivo de cada um está na tabela do corpo.

**Pontos a saber**
- #2015: segundo o roteiro, nenhuma frase do dono trata de dois detalhes dele: vale a rodada ainda aberta com todas as partes verdes, e a prova pode vir de alguns commits atrás. Vale contar ao dono no PR da main.
- #2021, #2034 e #2040 entraram sem o rótulo. O corpo diz.
- #2049: com a cópia saem a mensagem, o autor, a data e os nomes locais do commit; o conteúdo está no servidor.

### O que a catraca acusa contra a main
A da main (`tests/catraca.py --modo regras --base origin/main`), rodada aqui no `commit:`: rc 1 com **18 violações**, mais a linha que avisa que o título não declara a `R-QA`. São as da seção 1.3 do roteiro, sem nenhuma a mais:

| Violações | O quê | O que cobre |
|---|---|---|
| 11, `R-CONFORMIDADE` | Arquivos protegidos: `ci.yml`, `diario.yml`, `forge-check`, `forge-mutante`, `forge_check_provas.py`, `forge_check_transcript.py`, `forge_git.py`, `forge_pareceres.py`, `forge_tamanho.py`, `hooks/conformidade.py` e `tests/catraca.py` | rótulo em cada PR; decisões da tabela acima para os que afrouxam |
| 4, `R-CONFORMIDADE` | Trechos protegidos trocados no #2020, de itens para cartões; o número segue 20 | dono, 30/12 11:03 |
| 2, `R-CONFORMIDADE` | Testes que saíram com as provas locais do #2058 | dono, 31/12 10:44 |
| 1, `R-QA` | Condição apagada no #2058, sem mutante; isenção declarada na spec | **em aberto com o dono** |

Contra a develop, o check `catraca` do PR passa. As 29 violações da catraca nova contra a main são do relato do autor; não repeti essa rodada.

### Os 50 testes com valor esperado trocado
A catraca da main aponta 50, em 18 arquivos, e são os 50 da tabela do corpo. Os seis a mais que os 44 do roteiro são do #2082, em `test_testes_tocados.py`. Lidas as linhas que saíram:
- **Mais estritos:** #2005 e #2032 (a lista fechada recusa), #2034 (botão e três pareceres), #2039, #2075 (para sem ler os checks exigidos) e a parte do link no #2082.
- **Só texto, lugar ou formato:** #2007, #2026, #2028, #2051, #2052 e os outros cinco do #2082, que seguem exigindo a saída 2 e o caminho acusado.
- **Acompanham a mudança decidida:** #2012, #2015, #2021, #2027, #2038, #2047 e #2058.

### Testes e CI
- ci: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94 verde
  Run 53178334904: suíte 10/10, teto de pulados, instalação, mutação, passos e verificações longas em pass; catraca em pass (run 53178334977). Só os status que esperam os pareceres seguem pendentes.
- A rodada da develop em e55f36e811ddee19a3667a4af56e00970cc1d129 (53175568886) terminou em success.
- Os 249 pareceres da leva (review, QA e segurança de cada PR) estão todos aprovados.

### Não verificado
- Suíte e mutação à mão: valem as do CI.
- Lidos só em parte: `hooks/conformidade.py`, `tests/catraca.py`, `bin/forge-copia`, `bin/forge-testes` e `bin/forge_parecer_de_volta.py`. Para o resto deles valem os pareceres de cada PR.
- O placar de mutação e o bench da versão, que o corpo declara não medidos, e a atualização de um projeto de ponta a ponta.

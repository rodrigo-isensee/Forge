---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: b1afe43697f3fb5ec207ca997c2408d9aa171c59
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.4009)

## Achados
- A7 (recomendado) scripts/suite-paralela.py:558 · `.gitmodules` que é atalho para fora do repositório: se o alvo passa a esconder o submódulo durante a suíte, a develop reprova e aqui passa, fora da lista do PR. O git recusa versionar esse atalho. Comparar o conteúdo do alvo ou declarar.
- A8 (recomendado) changelog.d/v049-controle-git-neutro-2.md:2 · O fragmento diz que o commit durante a suíte só reprova se muda arquivo com filtro; com submódulo, o que muda o `.gitmodules` também reprova, como o PR já diz. E o PR conta 37 mutantes, mas são 38: nove desta volta, não oito.

## Parecer
**Aprovado.** A volta E1.3979 fechou os dois achados do review anterior e, no código, também o que a segurança e o QA apontaram sobre o `.gitmodules`. O que sobra não devolve o PR.

**afrouxamento real: sim, declarado.** As sete situações da tabela "O que a develop reprova e aqui passa" esperam a decisão do dono. Este parecer não a substitui: sem ela, o PR não deve ser mesclado.

### Achados do parecer anterior
| Achado | Fechado? | Prova |
|---|---|---|
| A5 (bloqueante): filtro por processo que já falhava e filtro que lê dado externo, fora da lista | sim, declarados | As duas primeiras linhas da tabela do PR trazem os dois, com causa e lugares. O teste `test_falha_ou_resposta_do_filtro_com_a_config_igual_nao_e_vista` fixa os dois e mostra que editar o arquivo segue reprovando. O filtro por processo, refeito nas minhas sondas, reprova na develop e passa aqui, como declarado; o do dado externo vale pelo teste do autor, porque a minha montagem não o reproduziu |
| A6 (recomendado): `core.quotePath` com a causa errada | sim, declarado | A última linha da tabela diz que a causa não é deixar de rodar programa, só a grafia do nome. Minha sonda confirma: reprova na develop, passa aqui |

As sondas do parecer anterior (S3 e S4) pediam "reprova ou consta da lista"; agora constam.

### O que o delta muda no código
- O submódulo de pasta vazia ou apagada entra na comparação, e o `.gitmodules` que o git não lê reprova. Nas minhas sondas, cinco casos que o commit anterior aceitava agora reprovam, como na develop: `.gitmodules` ilegível com o submódulo cheio, vazio e apagado, e o submódulo apagado que a config do usuário ou um commit passa a esconder.
- Não achei reprovação nova sem motivo: `.gitmodules` bom, em conflito de merge, como atalho parado ou como pasta, submódulo só no índice e nome com `:`, parados, passam como na develop. A config do usuário mudada com o submódulo vazio reprova só aqui, e o PR já diz isso.
- A leitura que falha diz o caminho, o motivo e o que fazer.

**O A7:** é o único caso novo que achei fora da lista. Não bloqueia porque o git não versiona `.gitmodules` como atalho, então só aparece se alguém o cria à mão na pasta, e o conteúdo da árvore segue comparado. Já passava no commit anterior.

### Tamanho e corpo do PR
- **Tamanho:** cabe. São 106 linhas somadas e 11 tiradas em `scripts/suite-paralela.py` contra a develop (`2ded76de5`), o único arquivo de código; o teto é 150.
- **Corpo do PR:** legível, e certo no que conferi, salvo a contagem de mutantes do A8. Batem: a soma dos 1400 casos, os 71 testes, os 35 da classe `DuranteASuite` e os três dos cinco testes novos que falham no código anterior.

### CI deste commit
As dez partes da suíte, as cinco specs de mutação, a instalação e a `catraca` estão verdes; só a `bateria` espera o parecer.

- ci: b1afe43697f3fb5ec207ca997c2408d9aa171c59 verde

### Provas executadas
- Delta lido: `d3a4f9400..b1afe4369`.
- `tests.test_controle_git_neutro`: 71 testes, OK.
- Os cinco testes novos sobre o código de `d3a4f9400`: três falham, dois passam.
- 26 sondas minhas em repositório de brinquedo, na develop, no commit anterior e neste.

### Não verificado
- Os 1400 casos do autor: conferi a soma, não refiz a rodada.
- Os mutantes não rodaram aqui: a prova é a mutação do CI.

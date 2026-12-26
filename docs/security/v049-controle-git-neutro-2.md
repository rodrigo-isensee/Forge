---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: b1afe43697f3fb5ec207ca997c2408d9aa171c59
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.4008)

- ci: b1afe43697f3fb5ec207ca997c2408d9aa171c59 verde

## Gatilhos
Gatilhos: controle do Forge (`scripts/suite-paralela.py`, a conferência da árvore pela suíte).

## Conclusão
**Aprovado.** A volta E1.3979 fechou o A7 no código e o A8 no texto do PR. Sobrou um achado recomendado, o A9, num arranjo sem caminho de ataque realista.

**A aprovação não decide a tabela do PR.** Ela traz situações que a develop reprova e aqui passam, e aceitá-las é do dono. Até a resposta, o PR não deve ser juntado.

## Achados
- A9 (recomendado) scripts/suite-paralela.py:531 · não explorável: submódulo cujo nome começa com `:` tem a marca do índice lida como padrão de busca, não como nome. Já sujo e marcado `assume-unchanged` durante a suíte, reprova na develop e aqui passa. Ler o nome como literal ou declarar no PR.

## Achados da rodada anterior
- **A7 (bloqueante): fechado.** As três sondas do parecer anterior reprovam agora, como na develop:

| Sonda | Resultado neste commit |
|---|---|
| S1: `.gitmodules` com a linha `[z`, submódulo cheio, vazio ou apagado | reprova, e o recado aponta `.gitmodules` e o motivo |
| S2: submódulo apagado; `diff.ignoreSubmodules all` do usuário durante a suíte | reprova: `(git config)` |
| S3: submódulo apagado; commit do `.gitmodules` com `ignore = all` durante a suíte | reprova: `(índice), .gitmodules` |

  Sem mudança, o submódulo apagado segue aceito nos dois. Na família inteira, 208 casos medidos em 8 lugares, nenhum reprova só na develop.
- **A8 (recomendado): fechado por declaração.** As três situações estão na tabela do PR com a causa certa. Medi de novo a do monitor retirado e a do `core.quotePath`; a do caminho dos ganchos sem valor vale pela medida do parecer anterior.

## A tabela do PR afrouxa alguma regra?
**Nenhuma regra com ID, teste protegido ou configuração de teste muda. O controle, porém, deixa de acusar o que a tabela lista**, e por isso a pergunta vai ao dono.

O que se perde é o aviso de que um programa externo (filtro ou monitor) falhou ou mudou de resposta. A mudança de arquivo não se perde: nos 20 casos de filtro e monitor em que também editei o arquivo durante a suíte, os 20 reprovaram aqui.

Pergunta para o dono:

> A conferência da suíte deixa de rodar programas definidos na config do git e, por isso, não avisa mais quando um deles falha ou muda de resposta; mudança em arquivo continua reprovando.
> Você aceita essa troca, com as sete situações da tabela do PR 1742, ou prefere que a suíte continue reprovando nelas?

## Detalhe dos achados
**A9.** Severidade informativa. Evidência: com o submódulo `:s` já sujo, `git update-index --assume-unchanged -- :s` durante a suíte reprova na develop e passa aqui; com o nome `s`, reprova nos dois. O mesmo com `:/s` e `:(top)s`. Com a pasta apagada, os quatro nomes reprovam nos dois.

Por que não é explorável: exige um submódulo com esse nome, que o Forge não tem, e só a marca escapa, porque o conteúdo do submódulo é lido à parte. O código anterior já passava o nome do mesmo jeito. Correção mínima: ler as marcas com o nome literal (`:(literal)` antes de cada nome). Esforço P. Dono: autor do PR.

## Provas executadas
- Delta lido: `d3a4f9400..b1afe4369`; no domínio, só `scripts/suite-paralela.py`. As leituras novas passam pelo git protegido, e o caminho do recado de falha sai por `neutro`.
- Develop (`2ded76de5`) e este commit lado a lado, em repositório de brinquedo:

| Família | Casos | Reprova nos dois | Passa nos dois | Só reprova aqui | Só reprova na develop |
|---|---|---|---|---|---|
| Submódulo e `.gitmodules` | 208 | 121 | 44 | 43 | 0 |
| Filtro e monitor da tabela | 40 | 15 | 4 | 6 | 15, todos declarados |
| Config do usuário, 51 chaves | 510 | 164 | 345 | 0 | 1, o `core.quotePath`, declarado |

- `tests.test_controle_git_neutro`, na minha cópia: 71 testes, OK.
- CI deste commit (run 51977292174): as dez partes da suíte, as verificações longas, a instalação, a `catraca` e as cinco specs de mutação verdes; só `bateria` pendente, à espera do parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O delta não toca dependência, workflow nem credencial. Li o delta e não vi segredo; o varredor de segredos não está nesta máquina. Não montei 8 casos (`.gitmodules` como atalho, que o git recusa adicionar). Seguem sem medida a config do git do sistema e o gancho definido pela config, do git 2.54 em diante, lacunas que o PR declara.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: d3a4f9400c5fc2aa8e37fd8f42fa5ed0d23031ef
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.3976)

## Achados
- A5 (bloqueante) scripts/suite-paralela.py:537 · Duas situações de filtro reprovam na develop, aqui passam e estão fora das cinco do PR: filtro por processo, não obrigatório, que já falhava; e filtro cuja resposta muda por um dado externo (chave, regra), com programa e config iguais. Declarar.
- A6 (recomendado) scripts/suite-paralela.py:547 · O PR diz que tudo o que sobra vem de não rodar programa. `core.quotePath` do usuário trocado durante a suíte, com nome acentuado listado, reprova na develop só pela grafia. É o A8 da segurança: declarar com a causa certa.

## Sondas
- S3 · filtro com `filter.x.process` que sai sem responder, sem `required`; nada muda durante a suíte · espera: reprova, como na develop, ou consta da lista do PR · obtido: passa e não consta
- S4 · filtro `clean` que lê uma chave fora do repositório; durante a suíte a chave muda e a data do arquivo vence · espera: reprova, como na develop, ou consta da lista do PR · obtido: passa e não consta

## Parecer
**Reprovado**, só porque a lista do que passa a ser aceito está incompleta (A5). É ela que o dono vai julgar, e o critério de reversão do PR se apoia nela. No que este review mediu, o código não precisa mudar: basta o texto do PR. O A7 da segurança, no mesmo commit, pede mudança de código; a volta deve tratar os dois juntos.

**afrouxamento real: sim.** A lista:

| Situação | Declarada no PR |
|---|---|
| As cinco do PR (quatro de filtro, uma de monitor) | sim, à espera do dono; não pesaram no veredito |
| Filtro por processo, não obrigatório, que já falhava | **não** (A5) |
| Resposta do filtro que muda por dado externo a ele | **não** (A5) |
| Submódulo vazio ou apagado e `.gitmodules` ilegível (A7 da segurança, que não refiz) | **não** |

O A6 é diferença, mas não perda: a árvore é a mesma, e a edição do arquivo acentuado segue reprovando. O monitor retirado da config do usuário, que também medi, cabe na quinta situação do PR.

O Forge não tem submódulo nem arquivo com filtro: nele, nenhuma das situações do A5 acontece hoje.

### Texto sugerido para o A5
Trocar as quatro linhas de filtro por uma regra só: "Qualquer mudança só na resposta do filtro, ou falha dele, obrigatório ou não, antes ou durante a suíte, com o arquivo e a config iguais: o programa mudou, sumiu, falha ou lê um dado que mudou". O fragmento de changelog já diz isso em geral ("a troca do que eles respondem deixa de ser vista"); a tabela do PR é que é mais estreita.

### As perguntas do brief
1. **Os cinco casos do A1:** a família reprova agora. O parecer anterior não listou os cinco; montei 11 formas, sem usar as do autor: regra citada por caminho relativo, `include` dentro de `includeIf`, config incluída ilegível, `HEAD`, ramo e pacote por atalho, objetos emprestados em cadeia, objeto de árvore apagado, `packed-refs` apagado, pasta comum trocada e atributos por `include`. As dez que a develop reprova reprovam aqui, no submódulo, no aninhado, na worktree ligada, no submódulo com o git em `.git/modules` e na cópia. A 11.ª passa nas duas. O A2 e o A3 do parecer anterior também estão resolvidos.
2. **Leitura à mão:** saiu inteira. Nenhuma das funções e constantes dela sobrou, nem o `import glob`. São 92 linhas somadas e 10 tiradas contra a develop, dentro do teto.
3. **Testes com valor trocado:** têm motivo. Dos que existiam na develop, só muda `test_suite_sem_o_modulo_reprova_e_nao_roda_o_git_cru`, já aceito. Os da volta anterior que mudaram de sentido (arquivo ignorado e objeto novo no submódulo) agora seguem a develop; os que sumiram tratavam da leitura à mão ou foram juntados em casos por família.
4. **Contagem do autor:** confere. Refiz as situações dele neste commit: 670 casos, 543 reprovam nos dois, 47 passam nos dois, 45 só aqui e 35 só na develop, que são as cinco situações nos sete lugares.
5. **Sobra outra situação:** sim, as do A5 e do A6. Nos meus 196 casos, 17 só reprovam na develop: dez são do A5 (as duas situações, nos cinco lugares), um é do A6, um é o do monitor e cinco são de filtro obrigatório sem programa definido, que cabem na primeira situação do PR.

### CI deste commit
As dez partes da suíte, a mutação das quatro specs, a instalação e a `catraca` estavam verdes; só a `bateria` esperava o parecer.

- ci: d3a4f9400c5fc2aa8e37fd8f42fa5ed0d23031ef verde

### Provas executadas
- `tests.test_controle_git_neutro`: 66 testes, OK.
- `estado_da_arvore` e `conferir_arvore` da develop (`2ded76de5`) e deste commit, lado a lado, em repositório de brinquedo: os 670 casos do autor e os meus 196.
- Os mutantes não rodaram aqui: a prova é a mutação do CI.

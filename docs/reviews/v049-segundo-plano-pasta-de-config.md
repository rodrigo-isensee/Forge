---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-pasta-de-config
commit: e664faf48b81bdd8ce96b964a865f79c85fe53d0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (SEGUNDO-PLANO-CONFIG-DIR, PR 1728)

Etapa E1.3839, brief v049-tech-lead-1946, head e664faf4, base 8eb3ce53. Primeira rodada. Instância distinta do autor (E1.3638 e E1.3776).

afrouxamento real: não. A pasta da variável é somada à de sempre, nunca a substitui: tudo o que o hook decidia antes ele segue decidindo igual, e passa a decidir casos que antes só registrava como dúvida. Nenhum teste saiu; os três mutantes antigos com o trecho atualizado guardam o mesmo defeito.

## Parecer
Aprovado, sem achados.

- **Requisito:** com `CLAUDE_CONFIG_DIR` absoluta e sem link, o hook decide nas duas formas do transcript; vazia, relativa, com link ou com `..`, vale só a pasta de sempre. É o que o item pede, nem mais nem menos.
- **Segue recusando tudo o que recusava?** Sim. Comparei a função do caminho na base e no head, em 527 combinações de variável e caminho: nenhuma decisão da base se perdeu ou mudou de arquivo; as 9 diferenças são decisões novas, todas com a variável válida.
- **O uso comum, sem a variável, fica igual?** Sim: nenhuma diferença nas combinações sem ela.
- **Mudança mínima?** Sim: `hooks/segundo_plano.py` +13 −3, uma função pequena e a troca de `==` por `in` nas duas formas. As exigências de sessão, agente, nível, link e arquivo regular não mudaram e valem para as duas pastas.
- **Custo:** a resolução do caminho, medida em processo, foi de 319 para 342 µs sem a variável e de 341 para 479 µs com ela, muito abaixo do custo de abrir o Python. O teto do corpus dos hooks mede só `conformidade` e `parecer`, que não carregam este módulo.
- **Testes e mutantes:** 8 testes novos na classe `PastaDeConfig`, com os casos de dúvida montados para recusar se a guarda cair. A spec nova cobre a condição e os dois lados do retorno; o CI rodou as três specs do diff.
- **Commits e fragmento:** dois commits em Conventional Commits, `changelog.d/` no formato, sem ADR nova necessária.

Provas nesta cópia: `tests.test_hook_segundo_plano`, 44 testes OK; `tests.test_ambiente_git.LeituraEstatica`, 11 OK; `tests.test_forge.SaidaSanitizada` com `tests.test_testes_tocados.MapaDoForgeCheck`, 11 OK. Suíte e mutação: só no CI.

- ci: e664faf48b81bdd8ce96b964a865f79c85fe53d0 verde
`gh pr checks 1728`, lido com o PR neste head: todos verdes fora `bateria (espera parecer)`, pendente pelo parecer.

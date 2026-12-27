---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.9
branch: melhoria/release-0.50.9
commit: a5e93b0ab244345f48caccf2b3c6822962d31315
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: leva da 0.50.9 contra a main (release-0.50.9 E2.4, PR 1838)

Aprovado, sem bloqueante. Nas sondas, a limpeza com os PRs juntos só apagou a cópia que devia sair. A leva afrouxa quatro pontos, todos com ordem do dono e na tabela do corpo. Fica uma recomendação de texto, não explorável.

Lido: `origin/main..a5e93b0a`, com a main em 60876cdca e a develop em 460918639: 23 PRs e a marca. Em `bin/`, `hooks/` e `scripts/` li o diff; dos testes, a lista da catraca.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-check`, `hooks/`), remoção de arquivo fora do sandbox, dependência de terceiros reaproveitada entre cópias.

- ci: a5e93b0ab244345f48caccf2b3c6822962d31315 verde

## Achados
- A1 (recomendado) README.md:42 · não explorável: o texto diz que a limpeza ao fechar não apaga cópia em uso; o corpo do PR explica que, nesse momento, ela só olha o uso recente. Quem lê só o README não vê o aviso. Alinhar a frase ao corpo.

## Sondas

## A limpeza vista em conjunto
PRs 1805, 1824, 1832, 1833, 1834 e 1835. **Não achei nada que os seis juntos apaguem e que nenhum apague sozinho.**

Sonda em repositórios temporários, com a ferramenta real: 14 cópias terminadas, todas com os seis registros, um parecer já enviado e o compilado gerado. Treze ganharam uma coisa a mais.

| Cópia | `--apagar` | `--apagar --enviadas` |
|---|---|---|
| só o que os PRs soltam | sai | sai |
| parecer diferente do enviado; outro nome na pasta de pareceres; outro nome em `.forge/run/` | fica | fica |
| `.env`; pasta de dependências ignorada; arquivo do projeto mudado | fica | fica |
| repositório aninhado em pasta ignorada; stash; config fora da lista; histórico trocado | fica | fica |
| commit não enviado: na branch, só no reflog, só numa tag | fica | fica |

- **As que ficaram:** mesmos arquivos e conteúdo de antes, fora o índice do git, que não comparei. O `limpar` também recusou as 13, no primeiro modo e no segundo.
- **Em volta:** o repositório principal e as pastas `deps` e `deps-espera` não mudaram.
- **Por que a soma não abre caminho:** as exceções do 1824 e do 1832 só tiram linhas da lista do `git status`. As conferências de commit, stash, config, histórico trocado e repositório aninhado rodam depois e à parte (`bin/forge-copia`, `sujeira`). O 1833 relê tudo após a última consulta à rede, com as mesmas exceções.
- **Sobra de git interrompido (1834, 1835):** por leitura. Só sai o nome exato, parado há mais de 24 h, sem processo com ele aberto; na base, com a trava dela. Não decide se uma cópia sai. No sandbox a ferramenta se recusa a apagar, e não contornei: a prova de apagar é a do CI.

## Os outros PRs em conjunto
- **Dependências (1820, 1822, 1823, 1831):** juntos, fecham o ciclo sem ninguém rodar comando: a cópia instala, a espera nasce e o atalho a promove. O resto de risco é o que o dono aceitou na D2 (14/12) e já foi sondado no 1820. O alcance segue no mesmo projeto, com a mesma chave. A promoção e a limpeza usam a mesma trava.
- **Base do histórico (1821, 1835):** a busca local confere o hash do que recebe, e a base não coleta objetos sozinha. A cópia que depende dela não perde histórico pela limpeza da sobra.
- **Promoção (1807, 1827, 1830):** o hook usa o script do plugin, compara as refs com o remoto e recusa na dúvida. O merge pelo agente não muda, e a catraca segue exigida antes dele.
- **Sessão e projeto (1811, 1815, 1818, 1825, 1826, 1828):** acrescentam recusa ou aviso. O 1826 deixa de abrir o repositório à parte e diz isso na tela.
- **Fábrica (1742, 1819, 1829):** o 1829 só recusa mais; o 1819 muda o comando sugerido; o 1742 está na tabela abaixo.

## As notas descrevem furo aberto?
Não. Li as 28 entradas da seção 0.50.9 e o corpo do PR. Os limites citados são de uso ou de estado local da própria pessoa, sem caminho de ataque de fora. O aviso da limpeza ao fechar orienta quem atualiza e deve ficar.

## Afrouxamento
afrouxamento real: sim

A marca em si não afrouxa nada. Na leva contra a main são quatro, os mesmos do corpo:

| PR | O que muda na regra | Ordem do dono |
|---|---|---|
| 1742 | a conferência da árvore nos testes deixa de reprovar em nove situações; mudança em arquivo segue reprovando | 26/12 18:14, gravada depois do merge; sem rótulo |
| 1807 | o agente tira do rascunho o PR de promoção para a homolog, só com a conferência aprovada | 25/12 22:14 |
| 1824 | a cópia terminada sai com os seis registros de `.forge/run/`, que se perdem | 26/12 12:53 |
| 1832 | a cópia terminada sai com o parecer igual a um arquivo já enviado; nenhum conteúdo se perde | 26/12 12:53 |

- **Rotulados que não afrouxam:** 1822 (só texto do brief), 1829 (só recusa mais) e 1831 (muda quem trava a chave, não quem ganha confiança).
- **Sem rótulo, aceitam ou fazem mais:** 1820, 1821, 1830, 1834 e 1835. O corpo os declara; nenhum tira guarda protegida.
- **Catraca contra a main, rodada aqui:** as sete violações do corpo, todas `R-CONFORMIDADE`, e os mesmos 13 testes com valor esperado trocado. Para os motivos das trocas, vale o parecer de cada PR.
- **Rótulo:** os PRs para a homolog e para a main precisam do `afrouxa-regra`, com `R-CONFORMIDADE` no título.

## A marca
Contra a develop, só a versão nas duas `plugin.json`, o `CHANGELOG.md` e os 23 fragmentos apagados. Nenhum código novo.

## Limites
- Suíte e mutação não rodaram aqui; vale o CI, que tem a develop como base. A rodada com a base main só se conhece no PR para a main.
- A sonda usou clones; a worktree ficou com os testes do CI.
- Não ensaiei a promoção de dependências nem a limpeza num projeto real, nem a atualização da 0.50.8 para a 0.50.9.
- Os PRs 1836 e 1837 ficam para a 0.51.0, por ordem do dono, e não entram neste parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo; vale a D2 de 14/12.

- **CI de a5e93b0a:** run 52113848133, `success`: suíte 10 de 10, instalação e mutação; catraca verde à parte. Falta só a etapa que espera os pareceres.
- **Rodado aqui:** a sonda nos dois modos, os 14 testes de `tests/test_forge_copia_rele_status.py` e a catraca contra a main.
- **Segredos:** busca por formas conhecidas de token e chave privada nas linhas novas da leva: nenhuma.
- **Lacuna:** varredores de segredo, de dependência e de workflow não estão no PATH.

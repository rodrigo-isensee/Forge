---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: 3fb28763dabccb51c3c647aef88213263292a150
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1668, VD-3 no repositório de dentro)

Escopo: `comparar_com_o_cache_do_projeto` em `bin/forge-check`, os testes e as specs de mutantes, de `67aa9d5c` a `3fb28763`.

**Afrouxamento real: sim, neste head**, por um caminho só (A1). O defeito do item (o repositório sem marcador dentro do projeto) está consertado. Corrigido o A1 como descrito abaixo, a resposta passa a ser não.

## Gatilhos
Gatilhos: guarda de versão VD-3.

## Achados
- A1 (bloqueante) bin/forge-check:13621 · A lista do marcador testa todas as pastas acima antes do corte `[:1]`. Na versão da stack usada no CI, um `.forge` ilegível acima do projeto levanta erro de sistema e o bloqueio com atraso provado vira aviso. A 0.50.4 e a develop bloqueiam.

## Sondas
- S1 · avaliar_versao(cmd=pr) em P, com marcador e atraso provado; `.forge` da pasta acima de P é link para um nome de 300 letras; `is_file` com a regra da versão do CI · espera: bloqueio (0.50.4 e develop) · obtido: aviso, versão não conferida (File name too long)
- S2 · o mesmo arranjo de S1, rodado no repositório git sem marcador dentro de P · espera: bloqueio (0.50.4) · obtido: aviso, versão não conferida (File name too long)

## Detalhe dos achados
**A1.** Severidade: média. Esforço: P. Dono: `forge:tech-lead`.
- Evidência: em `bin/forge-check:13621` a compreensão percorre `(raiz, *raiz.parents)` inteira e só depois corta. A 0.50.4 parava no primeiro marcador; a develop só olhava o marcador sem cache nenhum. O erro sobe até `avaliar_versao` (`bin/forge-check:13767`), que o transforma em aviso.
- Limite da prova: a estação só tem versões mais novas da stack, em que `is_file` engole o erro e a sonda bloqueia. S1 e S2 rodaram com `is_file` trocado pela regra da versão 3.12, conferida na fonte oficial dela (só quatro erros são ignorados; permissão negada e nome longo sobem). Não rodei num interpretador 3.12 real. O CI fixa a 3.12.
- Caminho de ataque: quem escreve numa pasta acima do projeto (sessão aberta na pasta que contém vários projetos, ou outro usuário numa pasta compartilhada) cria ali um `.forge` que é link para nome longo, ou sem permissão de leitura. O `forge-check pr` com ferramenta atrasada volta a passar, sem tocar no projeto. Também ocorre sem ataque, com um `.forge` de outro usuário acima do projeto.
- Correção mínima: parar no primeiro marcador, `marcada = next(([pasta] for pasta in (raiz, *raiz.parents) if (pasta / ".forge" / "versao").is_file()), [])`. Testada numa cópia descartável: S1 e S2 voltam a bloquear e os outros 18 casos dirigidos não mudam.
- Teste pedido: S1 e S2 na classe `RepositorioDentroDoProjeto`, com um `is_file` que levanta erro na pasta acima do marcador (assim o teste morde em qualquer versão da stack), e o mutante que volta à lista com `[:1]`. Os trechos das specs que citam a linha mudam junto.

**Perguntas do brief**, por sonda nas três versões (0.50.4, develop, head):
- Marcador falso (arquivo, ou link para arquivo) no repositório de dentro ou entre ele e o projeto: esconde o cache do projeto e a guarda se cala. É igual na 0.50.4 e na develop.
- Marcador que é pasta, link quebrado ou link para pasta: não esconde; bloqueia, como na 0.50.4.
- Cache em dia plantado no repositório de dentro sem marcador: não muda para `ok`; vale o mais grave. Junto de um marcador falso no meio, cala, como na 0.50.4.
- Quem planta marcador no repositório de dentro ganha o `pr` sem a guarda, só ali. Não é pior que na 0.50.4. Na raiz do projeto, plantar ou tirar marcador não solta.
- Grade própria: 46656 combinações de marcador, cache e ponto de execução em quatro níveis de pasta, nos dois comportamentos de `is_file`: nenhuma perda contra a 0.50.4 nem contra a develop. A grade não tem o `.forge` ilegível; ele veio das sondas dirigidas.

## Plano em cartões
- Marcador falso no repositório de dentro (média, `forge:tech-lead`, esforço P): anterior a este PR e declarado pelo autor fora do item. Somar os caches de todas as pastas marcadas acima, e não só da primeira, o fecharia; tem de tratar o erro de leitura por pasta, para não reabrir o A1.
- Worktree do repositório de dentro posta fora do projeto (baixa, `forge:tech-lead`, esforço P): segue calada nas três versões; a procura do marcador não parte da cópia principal.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head verde, fora dos checks que esperam parecer ou rótulo. Rodados aqui: `tests.test_vd3_sem_marca` (48, OK) e as sondas, em pasta temporária. `gitleaks` não rodou: o diff não toca segredo nem configuração.

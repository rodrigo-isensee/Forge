---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c4-corpo-conferido
commit: 3db593d4dfb73a69675c326f1a2a7ded9ddc61e7
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.165, PR 1175, corte C4 do G2, D-A)

Gatilhos: controle de portão no `bin/forge-check` e no `bin/forge_pareceres.py` (leitura do status de parecer: `vigentes`, `publicado_no_pr`, `parecer agregar`).

CI do head 3db593d4: suíte 10/10, instalação e baterias verdes; o check `catraca` (run 47278491061) está vermelho, com a conferência em `failure`. O CI não está todo verde, e o parecer reprova pelo A1 de qualquer forma.

## O que confere
- M5.1: o corpo devolvido por `conferido` (`bin/forge_pareceres.py:210`) é o mesmo `str(c.get("body"))` do comentário lido pelo id na API, cujo sha256 foi comparado com a descrição (`:204`). O `target_url` só dá o id e a igualdade do `html_url`; nunca é seguido. Corpo de status que não confere sai `None` (teste `test_p1_vigente_que_nao_vale_sem_corpo_nem_anterior`).
- A rodada anterior (`rodada_anterior`, `bin/forge_pareceres.py:306-313`) passa pela mesma `conferido` (M4.1, M5.1, M5.2, M8.1). Ela só afrouxa ou aperta o G1.2 do revisor e não abre caminho de aprovação.
- `parecer agregar`: `reprovados` segue lendo o veredito do status (`bin/forge-check:4567`), então um `failure` nunca vira `success` ali.
- Mutantes da spec do item, com `--processos 1` e carga entre 2,8 e 4,0: `v049-g2-c4-corpo-conferido.json` 8/8 mortos e `-2.json` 3/3 mortos.

## Achados
- A1 (bloqueante) bin/forge-check:2371 · publicado_no_pr decide com campos de ler_frontmatter sem os erros, não com o (parecer, commit) conferido no M8.1 pela frontmatter() de forge_pareceres: `commit:<sha>` sem espaço ou chave repetida troca o commit do domínio e o veredito (S1, S2)

## Sondas
- S1 · status `parecer-seguranca` de d com `dominio_mais: [tests/]`, `tests/test_tela.py` mudado em e (head), corpo com `commit: <d>` e depois `commit:<e>` · espera: `commit: desatualizado: tests/test_tela.py mudou` · obtido: `[]` (sem a linha `commit:<e>`, a mesma montagem dá o desatualizado)
- S2 · status `failure` `reprovado` de d, corpo `parecer: reprovado` e depois `parecer:aprovado`, review exigido · espera: `parecer: o último parecer não é aprovado` · obtido: `[]` (o `forge-check pr` conta o review como aprovado)

## Detalhe dos achados
**A1 (média).** Na base, `publicado_no_pr` passava a `veredito_do_parecer` só `{"parecer": veredito, "commit": origem}`, valores que a leitura tinha conferido. Agora passa `ler_frontmatter(texto)[0]` (`bin/forge-check:2371`) e descarta a lista de erros. Os dois leitores divergem:
- `frontmatter()` (`bin/forge_pareceres.py:177-182`) só aceita `chave: valor` com espaço.
- `ler_frontmatter` (`bin/forge-check:260-281`) aceita `chave:valor`, e a última chave repetida vence (o erro "chave repetida" fica na lista descartada).

O M8.1 confere um texto, e a decisão do `pr` usa outro.

Caminho de ataque: quem publica pela conta aceita, com registro M4.1, sem ser autor do código (o M9.3 segue valendo depois), grava o corpo com uma segunda linha sem espaço. Com isso:
- um `failure` (C0-1: "o failure mais novo barra") passa a contar como aprovado no `forge-check pr` (S2);
- o domínio de um aprovado passa a ser medido de um commit escolhido no texto, não da origem conferida, o que fura o M11.1 e o M12.1 (S1).

O caminho do arquivo recusa a mesma chave repetida como violação. O do status a aceita calado, e fica mais fraco que o arquivo, o contrário do que o plano exige na seção 3.

Correção mínima (P), do dono `tech-lead` (E1.139):
1. Em `publicado_no_pr`, usar `campos = (ler_frontmatter(texto)[0] or {}) | {"parecer": veredito, "commit": origem}`, ou recusar o status quando os erros de `ler_frontmatter` não estiverem vazios ou quando o seu (commit, branch, pedido, tipo, parecer) diferir do conferido.
2. Levar S1 e S2 como testes de regressão em `tests/test_forge_pareceres.py` (classe `PrPeloStatus`) e um mutante que tire a sobreposição.

## Riscos aceitos e ferramentas
Sem risco aceito. Rodados aqui: S1 e S2 (sondas sobre `PrPeloStatus`, fora da árvore) e o forge-mutante das duas specs do item. A suíte inteira não rodou aqui (ordem do dono): vale o CI do head. As ferramentas de segredos e de workflow da skill não estão no PATH (lacuna). O delta não as pede: sem workflow e sem segredo.

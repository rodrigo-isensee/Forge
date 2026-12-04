---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-caminho-real
commit: 25b2518a131a3ab03f3cded25b2481ea3713af25
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1168, forge-copia no caminho pedido e limpar do clone em --detach)

Revalidação no head 25b2518a (E1.128), só o delta da volta 1. A 1.ª rodada (head 101f5f70, E1.112) fica no git.

**Afrouxa: não.** Gatilhos: script que apaga pasta (`shutil.rmtree`), guarda de limpeza (LIMPEZA-AO-FIM-DO-ITEM).

## Delta lido
`forge-check parecer delta`, intervalo `101f5f70..25b2518a`. No domínio: só `bin/forge-copia` (`sujeira`, `url_normal` novo, `fora_do_fechamento`). Fora do domínio: os testes, as duas specs de mutantes e o fragmento do changelog. Li também o delta de `tests/test_forge_copia.py` para conferir que os testes provam o que foi corrigido.

## Achados anteriores
- A1 (bloqueante, reflog no clone em --detach): corrigido. Em `bin/forge-copia:304`, o clone passa a usar `rev-list --all --reflog --not --remotes`, também no clone de branch, o que é mais conservador. Provas: `test_clone_em_detach_com_commit_so_no_reflog_fica`, que é o roteiro da S1, e `test_clone_de_branch_com_commit_so_no_reflog_fica`. M11 morto. A S1 refeita nesta máquina dá rc=2 e o clone fica.

## O que está provado no delta
- O limpar não apaga clone com trabalho não enviado:
  - O reflog do HEAD conta. Sonda local: clone de item posto em --detach, commit no HEAD solto, volta à base e branch local apagada com `branch -D`. Resultado: rc=2, "commit fora da origem".
  - O arquivo ignorado segura a cópia: `status --porcelain --ignored`, `bin/forge-copia:300`, `test_clone_com_arquivo_ignorado_fica`, M12. Uma cópia com cache ignorado também fica. Isso é mais conservador, não é risco.
- O clone de item em --detach fica: qualquer branch local diferente da padrão (`bin/forge-copia:332-334`) segura a cópia. Sem `origin/HEAD`, a padrão vira `refs/heads/` e toda branch local segura, o que também é conservador. Prova: `test_clone_de_item_em_detach_com_pr_aberto_fica`, M10. Sonda local, com commit não enviado na branch do item e o clone em --detach na base: rc=2. O teste antigo da branch local com PR mesclado passou a cobrir o commit que só o reflog guarda. Ele não afrouxa: a branch local agora é barrada antes, por M10.
- `url_normal` (`bin/forge-copia:317-320`, usado em `:330`) só tira a barra final e o `.git` final. Ele não normaliza caixa nem esquema, então uma grafia diferente faz a cópia ficar. Prova: `test_clone_em_detach_com_origin_escrito_de_outro_jeito_e_apagado`, M13.
  - Limite visto e não explorável: dois repositórios locais distintos, `<caminho>` e `<caminho>.git`, viram iguais. Sonda: o clone limpo do outro é apagado, e o mesmo clone com um commit não enviado fica, rc=2. Só sai o clone limpo, com tudo na origem dele: não há perda nem ganho para um atacante. Pela ordem do dono, isso vai a ideias, não a achado.
- Mutantes das duas specs do item, nesta máquina com carga abaixo de 8 e um processo por vez: 13 de 13 mortos (M1 a M8 e M9 a M13).

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: 25b2518a131a3ab03f3cded25b2481ea3713af25 verde

O CI do head está todo verde: run 47268225294, com baterias, instalação python 3.14, suíte 1 a 10 e teto de pulados, e catraca 47268294482. Só `bateria (espera parecer)` espera os pareceres. Nesta máquina rodaram só:
- a classe `tests.test_forge_copia.Limpar` (39 testes, OK);
- as sondas em pasta temporária;
- o forge-mutante das duas specs.

Ferramentas: diff, git e o interpretador local. Nenhuma varredura foi necessária.

---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-agentes-git-ponto-unico
commit: b4af760c61124d9939ffb9a4c78a3a52f5df1e7f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 GIT-FORA-DO-PONTO-UNICO, parte de hooks/agentes.py (E14.474), 1ª rodada

Gatilhos: hook (fora do sandbox), execução de comando vindo da config da pasta, ambiente herdado do processo.

Diff lido (base 1e2ac345 a b4af760c): `hooks/agentes.py:1123-1128`, `tests/test_hook_agentes_git.py`, `tests/mutantes/v048-agentes-git-ponto-unico.json` e o fragmento de changelog.

## Conferência
- Receita do ponto único: `hooks/agentes.py:1125` tira as GIT_* herdadas e acrescenta `GIT_SEM_TRANSPORTE` (`bin/forge-check:610`). `hooks/agentes.py:1126` põe `GIT_NEUTRO` (`bin/forge-check:605`) antes do `cat-file`. Isso é o mesmo que `git()` (`bin/forge-check:643-650`) monta para um comando fora de `GIT_REDE`. As únicas diferenças são `GIT_VALORES` e as opções de filtro, e as duas não fazem efeito aqui: `cat-file` está em `GIT_SEM_FILTRO` e `--batch-check` não passa conteúdo por filtro.
- Busca preguiçosa: `GIT_ALLOW_PROTOCOL=none` sozinho já fecha o transporte no git 2.43 do ambiente, que ainda não conhece `GIT_NO_LAZY_FETCH`. Assim nem o `remote.<n>.uploadpack` nem uma URL `ext::` do promisor rodam. Fiz a sonda num clone parcial com `remote.origin.url=ext::<script>` e `protocol.ext.allow=always`. Com o código do head, o objeto ausente volta `None` e nenhuma marca é criada. No controle, o mesmo `cat-file --batch-check` sem a receita rodou o script e criou a marca. Ou seja, a sonda é sensível.
- hooksPath e fsmonitor: `cat-file --batch-check` não dispara hook nem fsmonitor. Mesmo assim `GIT_NEUTRO` os zera. Na sonda, `core.fsmonitor=<comando>` na config da pasta não rodou.
- GIT_* herdadas: na sonda, `GIT_DIR` apontando para outro repositório e `GIT_CONFIG_PARAMETERS` com um `core.fsmonitor` não trocaram o repositório. O sha do outro repositório volta `None`, e o comando injetado não rodou.
- Entrada do lote: `ref` passa por `SHA_COMPLETO.fullmatch` (`hooks/agentes.py:1120`) antes do `stdin.write`. Nenhuma quebra de linha vira outra pergunta.
- Teste e mutante: `python3 -m unittest tests.test_hook_agentes_git` dá 2 testes OK no head. Apliquei o M1 à mão (sem `GIT_SEM_TRANSPORTE`), e `test_objeto_ausente_no_clone_parcial_nao_roda_o_uploadpack_da_pasta` falhou como deve. Depois restaurei o arquivo.
- ci: b4af760c61124d9939ffb9a4c78a3a52f5df1e7f verde

O CI acima é o run 46289097009, concluído com sucesso: suítes 1/5 a 5/5, passos, pareceres, python 3.14, verificações longas, instalação e teto de pulados. A catraca, que espera o rótulo, fica de fora.

## Detalhe dos achados
Não há achado. Sobra um ponto que não entra aqui: o `readline` do lote não tem limite de tempo próprio e depende do vigia do hook. Isso já existia antes, fica fora do delta e não tem caminho de ataque que o PR abra.

## Riscos aceitos e ferramentas
Não há risco aceito. Usei leitura estática, a sonda local descartável (em pasta temporária, removida) e o teste novo com o mutante M1. O varredor de segredos, o SAST, o auditor de dependências, os linters de workflow e o varredor de imagens não estão no PATH. Registro a lacuna e não instalei nada. O delta não toca workflow, dependência nem segredo.

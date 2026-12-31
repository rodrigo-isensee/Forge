---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-diario-alerta-e-pacotes
commit: 947cacb2e4b784fce0d540b320732673980ea08c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, aviso e pacotes do teste diário (E900.1112, PR 2006)

- ci: 947cacb2e4b784fce0d540b320732673980ea08c verde

## Gatilhos
Gatilhos: CI/CD (`.github/`)

## Achados

## Sondas

## Parecer
Aprovado, sem achado.

afrouxamento real: não. A busca do aviso fica mais restrita, a atualização da lista de pacotes lê menos origens, e a falha nas fontes do sistema continua reprovando o passo.

**Escolha da issue do aviso** (`.github/workflows/diario.yml:184`): o filtro por aplicativo só reduz o conjunto em que o aviso pode continuar. Sem issue aberta desse autor, o fluxo abre uma nova (`:188`). A busca real, só de leitura, devolveu com o filtro as mesmas issues que sem ele, todas do aplicativo do CI. Testes: `test_issue_de_outro_autor_nao_recebe_o_aviso` e `test_entre_as_abertas_escolhe_a_do_proprio_fluxo`.

**Alcance do filtro:** ele separa pelo aplicativo, não pelo fluxo. Neste head, o único trabalho com escrita em issues é o `cartao` (`:170`), e a permissão padrão do repositório é de leitura. Não há caminho para quem não tem escrita no repositório.

**Permissões:** iguais às da develop. O diff do fluxo só toca os dois comandos e os comentários deles; gatilhos, `permissions:` (`:13` e `:168`), ações fixadas por SHA e `persist-credentials: false` não mudam.

**Entrada nos comandos:** título fixo; os resultados e o endereço da execução chegam por variável de ambiente, entre aspas. Nenhum texto escrito por terceiros entra no script.

**Pacotes** (`:42`): os argumentos são os mesmos do `ci.yml:112` e do `release.yml:71`. Nenhuma opção desliga a verificação de assinatura. Testes: `test_falha_nas_fontes_do_ubuntu_reprova_o_passo` e `test_os_comandos_do_apt_sao_os_mesmos_do_ci`.

**Testes rodados aqui:** `tests.test_diario_alerta_e_pacotes`, 6 testes, OK. Suíte e mutação são as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, teste do diff e consulta só de leitura à API. O fluxo não foi disparado. Os analisadores de workflow e o de segredos não estão nesta máquina: lacuna, coberta pela leitura do diff.

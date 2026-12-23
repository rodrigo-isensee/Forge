---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-por-projeto
commit: fb780e25da3df8156ad267b2f399776e8d989e63
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049-copia-ancora-por-projeto (PR 1669, E1.3436)

- ci: fb780e25da3df8156ad267b2f399776e8d989e63 verde

Aprovado, sem achado. Li o diff inteiro de `c304887d0` a `fb780e25d`. Afrouxamento real: não. Nenhuma conferência saiu nem ficou mais fraca; muda o caminho da âncora, e a criação automática da espera segue desligada (`bin/forge-copia:668`).

## Gatilhos
Gatilhos: controle do Forge (classe C), comando que roda fora do sandbox, âncora que dá confiança às cópias.

## Achados

## Sondas

## Perguntas do brief
**O agente de um projeto faz um modelo dele valer com a âncora de outro? Não.** Quem lê (`:545-546`, `:606`) e quem grava (`:949`) tiram o modelo e o id da mesma casa, pela mesma função (`:530`). Desviar a casa leva os dois juntos.
- **`.claude-plugin/` criado no projeto:** o `deps --selar` passa à casa do Forge e promove só o que já estava na espera dela, com a conferência de sempre. As cópias do projeto seguem lendo a casa do projeto. Teste: `test_claude_plugin_criado_no_projeto_nao_mistura_o_par`.
- **Link na casa:** `do_modelo` resolve o caminho real antes do id. No `deps --selar`, `.forge`, `deps-espera` e `deps` são abertos nível a nível sem seguir link, e o que é link é recusado.
- **Pasta de cópias fora do lugar** (`wt/a/b`, ou uma casa aninhada dentro do projeto): dá outro id, sem modelo com âncora, e a cópia instala a própria. O agente não escreve na pasta de estado.
- **Última barreira:** mesmo com o id certo, `pelo_novo` compara o clone inteiro com a âncora, com sha256 por arquivo. Âncora alheia não valida conteúdo diferente do que ela descreve.

**`criar_e_abrir` segue link ou cria pasta fora do estado? Não.** Cada nível é criado e aberto pelo fd do nível de cima, com `O_NOFOLLOW` (`:831-841`), e o primeiro só se abre.
- **`deps` ou `<id>` já como link:** o `mkdir` dá "já existe", a abertura falha e o comando sai 1 sem escrever do outro lado. Testes: `test_destino_que_e_link_nao_e_seguido` e `test_seco_preve_a_pasta_que_e_link`.
- **Troca por link entre criar e abrir:** a abertura falha. **Troca depois de abrir:** o fd segue preso à pasta original, e o nível seguinte nasce nela, não no alvo do link.
- **Quem poderia trocar:** só quem escreve na pasta de estado. O `deps --selar` recusa rodar quando ela cruza o que o sandbox libera (`cruza_o_sandbox`).
- A troca no meio da chamada foi concluída por leitura, não executada.

**16 hex (64 bits) bastam? Sim, para este uso.**
- **Achar um caminho com o id de uma casa dada:** cerca de 2^64 contas, décadas de uma placa de vídeo a 2×10^10 por segundo (taxa suposta, não medida). É caro, não impossível.
- **Achar dois caminhos quaisquer com o mesmo id:** cerca de 2^32, barato. Só serve a quem escolhe o caminho dos dois projetos.
- **O que se ganha:** negar a economia ao outro projeto (espera recusada, cópia instala a própria). Não se ganha execução nem troca de conteúdo, porque o modelo continua em `<casa>/deps`, que o atacante não escreve, e precisa bater com a âncora. A segurança não depende do tamanho do id.

## Limites
- Dois ambientes que dividam a pasta de estado e montem projetos diferentes no mesmo caminho têm o mesmo id e voltam a se travar. É perda de economia, sem quebra de integridade, pela mesma conferência.
- Que o caminho real da casa é igual dentro e fora do sandbox não foi verificado aqui (o desenho o deixa ao `devops-engineer`). Se diferir, falha segura: a cópia instala a própria.

## Execução
- `python3 -m unittest tests.test_forge_copia_deps.PorProjeto tests.test_forge_copia_deps.Promover` no head: 30 testes, OK.
- CI do head (`gh pr checks 1669`): suíte, instalação de ponta a ponta e mutação das duas specs do diff verdes; 5 checks pulados (4 do push na develop e a cobertura informativa); só a `bateria` está pendente, à espera do parecer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale a D2. Ferramentas: revisão estática manual e os testes acima. Não usei varredor automático; o diff não toca workflow nem acrescenta dependência.

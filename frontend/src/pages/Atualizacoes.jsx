import React, { useCallback, useEffect, useState } from 'react'
import {
  Box,
  Typography,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Alert,
  Button,
  TextField,
  Stack,
  Divider,
  IconButton,
  Tooltip,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material'
import ContentCopyIcon from '@mui/icons-material/ContentCopy'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import RefreshIcon from '@mui/icons-material/Refresh'
import SystemUpdateAltIcon from '@mui/icons-material/SystemUpdateAlt'
import { toast } from 'react-toastify'
import { atualizacoesService } from '../services/atualizacoesService'

const CMD_LABELS = {
  status: 'Ver status (demo padrão)',
  status_destino: 'Ver status (com DESTINO/ORIGEM explícitos)',
  git_pull_demo: 'Atualizar repositório demo (git pull + tags)',
  solicitar: 'Registrar solicitação de atualização em produção',
  sync_com_tag: 'Sincronizar demo → produção com GIT_REF (tag)',
  sync_sem_tag: 'Sincronizar demo → produção (HEAD atual do demo)',
  pip_build_prod: 'Dependências + build frontend em produção',
  restart_prod: 'Reiniciar systemd produção',
  restart_demo: 'Reiniciar systemd demo',
  registrar: 'Registrar versão implantada em produção',
}

function CommandBlock({ cmdKey, text }) {
  const label = CMD_LABELS[cmdKey] || cmdKey

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text)
      toast.success('Copiado')
    } catch {
      const ta = document.createElement('textarea')
      ta.value = text
      document.body.appendChild(ta)
      ta.select()
      document.execCommand('copy')
      document.body.removeChild(ta)
      toast.success('Copiado')
    }
  }

  return (
    <Accordion disableGutters elevation={0} sx={{ border: '1px solid', borderColor: 'divider', mb: 1 }}>
      <AccordionSummary expandIcon={<ExpandMoreIcon />}>
        <Typography variant="subtitle2" sx={{ pr: 1 }}>
          {label}
        </Typography>
        <Tooltip title="Copiar comando">
          <IconButton
            size="small"
            onClick={(e) => {
              e.stopPropagation()
              copy()
            }}
            aria-label="copiar"
          >
            <ContentCopyIcon fontSize="small" />
          </IconButton>
        </Tooltip>
      </AccordionSummary>
      <AccordionDetails>
        <Box
          component="pre"
          sx={{
            m: 0,
            p: 1.5,
            bgcolor: 'grey.100',
            borderRadius: 1,
            fontSize: 12,
            overflow: 'auto',
            whiteSpace: 'pre-wrap',
            wordBreak: 'break-all',
          }}
        >
          {text}
        </Box>
      </AccordionDetails>
    </Accordion>
  )
}

export default function Atualizacoes() {
  const [loading, setLoading] = useState(true)
  const [data, setData] = useState(null)
  const [versaoSolicitar, setVersaoSolicitar] = useState('')
  const [notaSolicitar, setNotaSolicitar] = useState('')
  const [versaoRegistrar, setVersaoRegistrar] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const s = await atualizacoesService.obterStatus()
      setData(s)
    } catch (e) {
      console.error(e)
      toast.error(e.response?.data?.detail || 'Erro ao carregar atualizações')
      setData(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const handleSolicitar = async () => {
    if (!versaoSolicitar.trim()) {
      toast.warning('Informe a versão (ex.: v1.2.0)')
      return
    }
    setSubmitting(true)
    try {
      await atualizacoesService.solicitar(versaoSolicitar.trim(), notaSolicitar)
      toast.success('Solicitação registrada em produção')
      setNotaSolicitar('')
      await load()
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Erro ao solicitar')
    } finally {
      setSubmitting(false)
    }
  }

  const handleRegistrar = async () => {
    if (!versaoRegistrar.trim()) {
      toast.warning('Informe a versão implantada')
      return
    }
    setSubmitting(true)
    try {
      const r = await atualizacoesService.registrar(versaoRegistrar.trim())
      toast.success(
        r.request_cleared
          ? 'Deploy registrado e solicitação atendida'
          : 'Deploy registrado',
      )
      setVersaoRegistrar('')
      await load()
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Erro ao registrar')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading && !data) {
    return (
      <Box display="flex" justifyContent="center" p={4}>
        <CircularProgress />
      </Box>
    )
  }

  return (
    <Box>
      <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 2 }}>
        <Stack direction="row" alignItems="center" gap={1}>
          <SystemUpdateAltIcon color="primary" />
          <Typography variant="h5" component="h1">
            Atualizações
          </Typography>
        </Stack>
        <Button startIcon={<RefreshIcon />} onClick={load} disabled={loading}>
          Atualizar painel
        </Button>
      </Stack>

      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Controle de versões e deploy para produção em{' '}
        <strong>{data?.production_app_root || '/opt/ControlTech_ERP'}</strong>. Apenas usuário{' '}
        <strong>master</strong> vê esta tela.
      </Typography>

      {!data?.production_dir_exists && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          Diretório de produção não encontrado: <code>{data?.production_app_root}</code>. Ajuste{' '}
          <code>PRODUCTION_APP_ROOT</code> no ambiente do backend se o caminho for outro.
        </Alert>
      )}

      {data?.manifest_warning && (
        <Alert severity="info" sx={{ mb: 2 }}>
          {data.manifest_warning}
        </Alert>
      )}

      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight={600}>
          Ambiente em execução (este backend)
        </Typography>
        <Typography variant="body2">
          <strong>Git:</strong> {data?.demo_git_describe}
        </Typography>
        <Typography variant="body2">
          <strong>Raiz do projeto:</strong> <code>{data?.project_root}</code>
        </Typography>
        <Typography variant="body2">
          <strong>Manifest:</strong> <code>{data?.manifest_path}</code>
        </Typography>
        <Typography variant="body2" sx={{ mt: 1 }}>
          <strong>DEMO_APP_ROOT</strong> (comandos): <code>{data?.demo_app_root}</code>
        </Typography>
        <Typography variant="body2">
          <strong>PRODUCTION_APP_ROOT:</strong> <code>{data?.production_app_root}</code>
        </Typography>
      </Paper>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight={600}>
          Estado em produção
        </Typography>
        {data?.deploy_state ? (
          <Stack spacing={0.5}>
            <Typography variant="body2">
              <strong>Versão registrada:</strong>{' '}
              <Chip size="small" label={data.deploy_state.deployed_version} color="success" />
            </Typography>
            <Typography variant="body2">
              <strong>Quando:</strong> {data.deploy_state.deployed_at}
            </Typography>
            {data.deploy_state.git_commit && (
              <Typography variant="body2">
                <strong>Commit:</strong> <code>{data.deploy_state.git_commit}</code>
              </Typography>
            )}
          </Stack>
        ) : (
          <Typography variant="body2" color="text.secondary">
            Nenhuma versão registrada ainda. Após implantar, use o formulário abaixo ou o comando{' '}
            <code>registrar_deploy_producao.sh</code>.
          </Typography>
        )}

        <Divider sx={{ my: 2 }} />

        {data?.update_request ? (
          <Alert severity="warning" icon={false}>
            <Typography variant="subtitle2">Solicitação ativa</Typography>
            <Typography variant="body2">
              Atualizar para <Chip size="small" label={data.update_request.target_version} /> em{' '}
              {data.update_request.requested_at}
            </Typography>
            {data.update_request.note && (
              <Typography variant="body2" sx={{ mt: 1 }}>
                Obs.: {data.update_request.note}
              </Typography>
            )}
          </Alert>
        ) : (
          <Typography variant="body2" color="text.secondary">
            Nenhuma solicitação pendente.
          </Typography>
        )}
      </Paper>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight={600}>
          Ações na interface
        </Typography>
        <Stack direction={{ xs: 'column', md: 'row' }} spacing={2} sx={{ mb: 2 }}>
          <TextField
            label="Solicitar atualização para (tag)"
            placeholder="v1.2.0"
            value={versaoSolicitar}
            onChange={(e) => setVersaoSolicitar(e.target.value)}
            size="small"
            sx={{ minWidth: 200 }}
          />
          <TextField
            label="Observação (opcional)"
            value={notaSolicitar}
            onChange={(e) => setNotaSolicitar(e.target.value)}
            size="small"
            fullWidth
          />
          <Button variant="contained" onClick={handleSolicitar} disabled={submitting}>
            Gravar solicitação
          </Button>
        </Stack>
        <Stack direction={{ xs: 'column', md: 'row' }} spacing={2} alignItems={{ md: 'center' }}>
          <TextField
            label="Registrar versão já implantada"
            placeholder="v1.1.0"
            value={versaoRegistrar}
            onChange={(e) => setVersaoRegistrar(e.target.value)}
            size="small"
            sx={{ minWidth: 260 }}
          />
          <Button variant="outlined" color="success" onClick={handleRegistrar} disabled={submitting}>
            Marcar como implantada
          </Button>
        </Stack>
      </Paper>

      <Typography variant="h6" sx={{ mb: 1 }}>
        Releases (manifest)
      </Typography>
      <TableContainer component={Paper} sx={{ mb: 3 }}>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Versão</TableCell>
              <TableCell>Data</TableCell>
              <TableCell>Tag Git</TableCell>
              <TableCell>Em produção?</TableCell>
              <TableCell>Solicitada?</TableCell>
              <TableCell>Resumo</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {(data?.releases || []).map((r) => (
              <TableRow key={r.version} hover>
                <TableCell>
                  <strong>{r.version}</strong>
                </TableCell>
                <TableCell>{r.released_at}</TableCell>
                <TableCell>
                  <code>{r.git_tag}</code>
                </TableCell>
                <TableCell>
                  {r.in_production ? (
                    <Chip size="small" label="Sim" color="success" />
                  ) : (
                    <Chip size="small" label="Não" variant="outlined" />
                  )}
                </TableCell>
                <TableCell>
                  {r.requested ? (
                    <Chip size="small" label="Sim" color="warning" />
                  ) : (
                    <Chip size="small" label="—" variant="outlined" />
                  )}
                </TableCell>
                <TableCell sx={{ maxWidth: 360 }}>{r.summary}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Typography variant="h6" sx={{ mb: 1 }}>
        Comandos para copiar no terminal (servidor)
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Ajuste se seus caminhos ou nomes de serviço forem diferentes. Execute como usuário com permissão (
        <code>sudo</code> quando indicado).
      </Typography>
      {data?.commands &&
        Object.entries(data.commands).map(([key, text]) => (
          <CommandBlock key={key} cmdKey={key} text={text} />
        ))}
    </Box>
  )
}
